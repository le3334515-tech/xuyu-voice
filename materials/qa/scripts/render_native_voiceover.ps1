param(
    [Parameter(Mandatory)] [string] $ScriptPath,
    [Parameter(Mandatory)] [string] $Destination
)

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Speech

$scriptData = Get-Content -LiteralPath $ScriptPath -Raw -Encoding UTF8 | ConvertFrom-Json
$renderRoot = New-Item -ItemType Directory -Force -Path $Destination
$speechFormat = [System.Speech.AudioFormat.SpeechAudioFormatInfo]::new(
    48000,
    [System.Speech.AudioFormat.AudioBitsPerSample]::Sixteen,
    [System.Speech.AudioFormat.AudioChannel]::Mono
)
$voices = @{ en = 'Microsoft Zira Desktop'; zh = 'Microsoft Yaoyao' }
$timings = @()
$clips = $scriptData.clips
if ($scriptData.cues) {
    $clips = foreach ($cue in $scriptData.cues) {
        foreach ($lang in 'zh', 'en') {
            [pscustomobject]@{
                lang = $lang
                id = $cue.id
                text = $cue.$lang
                start = $cue.start
                end = $cue.end
                room = [double]$cue.end - [double]$cue.start
            }
        }
    }
}

function Get-VoiceDuration([string] $Path) {
    $seconds = ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 $Path
    if ($LASTEXITCODE -ne 0 -or !$seconds) {
        throw "Could not inspect $Path"
    }
    return [double]::Parse($seconds, [Globalization.CultureInfo]::InvariantCulture)
}

foreach ($clip in $clips) {
    if (!$voices.ContainsKey($clip.lang) -or $clip.id -notmatch '^[a-z0-9][a-z0-9_-]*$') {
        throw "Invalid language or clip ID: $($clip.lang) / $($clip.id)"
    }
    if (-not $clip.text.Trim()) {
        throw "Empty narration for $($clip.id)"
    }

    $file = Join-Path $renderRoot.FullName "$($clip.lang)-$($clip.id).wav"
    $voice = $voices[$clip.lang]
    if ($clip.id -eq 'example' -and $clip.lang -eq 'zh') { $voice = 'Microsoft Huihui' }
    if ($clip.voice) { $voice = $clip.voice }
    $rates = @(-1, 0, 1, 2, 3)
    if ($null -ne $clip.rate) { $rates = @($clip.rate) }
    if ($clip.id -eq 'example' -and $clip.lang -eq 'en') { $rates = @(-2, -1, 0, 1, 2) }
    $target = if ($clip.room) { $clip.room - 0.18 } else { [double]::PositiveInfinity }

    foreach ($rate in $rates) {
        $syn = [System.Speech.Synthesis.SpeechSynthesizer]::new()
        try {
            $syn.SelectVoice($voice)
            $syn.Rate = $rate
            $syn.SetOutputToWaveFile($file, $speechFormat)
            $syn.Speak($clip.text)
        }
        finally {
            $syn.Dispose()
        }
        $seconds = Get-VoiceDuration $file
        if ($seconds -le $target) { break }
    }

    $tempo = 1.0
    if ($seconds -gt $target) {
        $tempo = [math]::Round(($seconds + 0.04) / $target, 3)
        if ($tempo -gt 1.14) { throw "Narration $($clip.lang)/$($clip.id) needs excessive speed-up: $tempo" }
        $tempoValue = $tempo.ToString('0.000', [Globalization.CultureInfo]::InvariantCulture)
        $tempFile = Join-Path $renderRoot.FullName "$($clip.lang)-$($clip.id)-timed.wav"
        ffmpeg -hide_banner -loglevel error -y -i $file -af "atempo=$tempoValue" $tempFile
        if ($LASTEXITCODE -ne 0) { throw "Could not fit narration $file" }
        Move-Item -LiteralPath $tempFile -Destination $file -Force
        $seconds = Get-VoiceDuration $file
    }

    $timings += [ordered]@{
        id = $clip.id
        language = $clip.lang
        file = $file
        duration = $seconds
        start = $clip.start
        end = $clip.end
        voice = $voice
        engine_rate = $rate
        tempo = $tempo
    }
}

$timings | ConvertTo-Json -AsArray | Set-Content -LiteralPath (Join-Path $renderRoot.FullName 'timings.json') -Encoding UTF8
$timings | ForEach-Object { '{0}/{1} {2:F2}s engine={3} tempo={4:F3}' -f $_.language, $_.id, $_.duration, $_.engine_rate, $_.tempo }
