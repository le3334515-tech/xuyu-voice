"""Measure geometry and frame pacing of the published Xuyu film player."""

import argparse
import asyncio
import json
from itertools import product

from playwright.async_api import async_playwright, expect


PUBLIC = 'https://xuyu-voice-ss4l4jfsras.qoder.zone'
BOUNDS = '''() => {
  const video = document.querySelector('dialog[open] video');
  const dialog = video.closest('dialog');
  const rect = el => {const r = el.getBoundingClientRect(); return [r.x,r.y,r.width,r.height]};
  const viewport = visualViewport;
  return {video:rect(video), panel:rect(video.parentElement), dialog:rect(dialog),
    scrolled:[scrollX,scrollY,dialog.scrollTop,viewport.scale,viewport.offsetTop],
    controls:video.controls, captions:[...video.textTracks].map(track=>track.mode),
    transform:getComputedStyle(video).transform,
    dialogTransform:getComputedStyle(dialog).transform};
}'''


OBSERVE = '''async ({seek, duration}) => {
  const video = document.querySelector('dialog[open] video');
  const dialog = video.closest('dialog');
  const capture = () => {
    const rect = el => {const r=el.getBoundingClientRect(); return [r.left,r.top,r.width,r.height]};
    return [...rect(video), ...rect(video.parentElement), ...rect(dialog),
      scrollX, scrollY, dialog.scrollTop, visualViewport.scale, visualViewport.offsetTop];
  };
  if (seek != null) {
    await new Promise((resolve,reject) => {
      const timer = setTimeout(() => reject(new Error('seek timed out')),15000);
      video.addEventListener('seeked', () => {clearTimeout(timer); resolve()}, {once:true});
      video.currentTime=seek;
    });
  }
  if (video.paused) await video.play();
  const created=performance.now();
  const layout=[];
  const frames=[];
  const quality = () => {
    const info=video.getVideoPlaybackQuality();
    return [info.totalVideoFrames,info.droppedVideoFrames];
  };
  const initialQuality=quality();
  let layoutHandle;
  let frameHandle;
  const recordLayout=()=>{layout.push(capture());layoutHandle=requestAnimationFrame(recordLayout)};
  const recordFrame=(now, frame)=>{frames.push([now,frame.mediaTime,frame.presentedFrames]);
    frameHandle=video.requestVideoFrameCallback(recordFrame)};
  layoutHandle=requestAnimationFrame(recordLayout);
  frameHandle=video.requestVideoFrameCallback(recordFrame);
  await new Promise(resolve=>setTimeout(resolve,duration));
  cancelAnimationFrame(layoutHandle);
  video.cancelVideoFrameCallback(frameHandle);
  const columns=layout[0].map((_,i)=>layout.map(row=>row[i]));
  const shift=columns.map(column=>Math.max(...column)-Math.min(...column));
  const media=[];
  const wall=[];
  let callbackGaps=0;
  for(let i=1;i<frames.length;i++){
    media.push(frames[i][1]-frames[i-1][1]);
    wall.push(frames[i][0]-frames[i-1][0]);
    callbackGaps+=Math.max(0,frames[i][2]-frames[i-1][2]-1);
  }
  const currentQuality=quality();
  return {seek, durationMilliseconds:performance.now()-created, shift,
    callbacks:frames.length, callbackGaps,
    qualityDelta:currentQuality.map((value,i)=>value-initialQuality[i]),
    minimumPts:Math.min(...media), maximumPts:Math.max(...media),
    maximumCallbackMs:Math.max(...wall),
    clipSize:[video.videoWidth,video.videoHeight], clipDuration:video.duration};
}'''


async def probe(browser, base, lang, device, options, surface, remove_backdrop):
    context = await browser.new_context(**options)
    page = await context.new_page()
    try:
        page_path = '/speak/index.html' if surface == 'studio' else '/'
        await page.goto(base.rstrip('/') + page_path + f'?lang={lang}', wait_until='domcontentloaded')
        modal = page.get_by_role('dialog')
        await expect(modal).to_be_visible(timeout=12000)
        if remove_backdrop:
            await page.add_style_tag(content='dialog[open]::backdrop {backdrop-filter:none !important;}')
        await page.wait_for_timeout(350)
        before = await page.evaluate(BOUNDS)
        start = modal.get_by_role('button', name='Play film' if lang == 'en' else '观看短片')
        if options.get('has_touch'):
            await start.tap()
        else:
            await start.click()
        await page.wait_for_function('document.querySelector("dialog[open] video").currentTime > 0.16', timeout=20000)
        after = await page.evaluate(BOUNDS)

        probes = []
        for seek, duration in [(None, 1100), (13, 1100), (32.2, 1100), (63.8, 1100), (112.3, 1100)]:
            probes.append(await page.evaluate(OBSERVE, {'seek': seek, 'duration': duration}))
        result = {'device': device, 'language': lang, 'before': before, 'after': after, 'samples': probes}
        print(json.dumps(result, ensure_ascii=False), flush=True)
        return result
    finally:
        await context.close()


async def main(base, profile, surface, remove_backdrop):
    async with async_playwright() as driver:
        def mobile(name, width, height):
            options = dict(driver.devices[name])
            options.pop('default_browser_type', None)
            options.update(viewport={'width': width, 'height': height}, screen={'width': width, 'height': height})
            return options

        devices = {'desktop': {'viewport': {'width': 1440, 'height': 900}},
                   'iphone-like': mobile('iPhone 13', 390, 844),
                   'android-like': mobile('Pixel 7', 360, 800),
                   'narrow-mobile': mobile('iPhone 13', 320, 568)}

        async def run_device(device, options):
            browser = await driver.chromium.launch(headless=True)
            try:
                return [await probe(browser, base, lang, device, options, surface, remove_backdrop) for lang in ('zh', 'en')]
            finally:
                await browser.close()

        default_profiles = ('desktop', 'iphone-like', 'android-like')
        await asyncio.gather(*(run_device(name, opts) for name, opts in devices.items() if name in (profile or default_profiles)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('base', nargs='?', default=PUBLIC)
    parser.add_argument('--profile', choices=['desktop', 'iphone-like', 'android-like', 'narrow-mobile'], action='append')
    parser.add_argument('--surface', choices=['home', 'studio'], default='home')
    parser.add_argument('--no-backdrop-filter', action='store_true')
    args = parser.parse_args()
    asyncio.run(main(args.base, args.profile, args.surface, args.no_backdrop_filter))
