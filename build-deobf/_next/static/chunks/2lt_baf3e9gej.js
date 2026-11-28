(globalThis.TURBOPACK || (globalThis.TURBOPACK = [])).push(["object" == typeof document ? document.currentScript :
  void 0, 48863, 31343, e => {
    "use strict";
    var t = e.i(43476),
      r = e.i(22016),
      n = e.i(75254);
    let a = (0, n.f)("waves", [
      ["path", {
        d: "M2 6c.6.5 1.2 1 2.5 1C7 7 7 5 9.5 5c2.6 0 2.4 2 5 2 2.5 0 2.5-2 5-2 1.3 0 1.9.5 2.5 1",
        key: "knzxuh"
      }],
      ["path", {
        d: "M2 12c.6.5 1.2 1 2.5 1 2.5 0 2.5-2 5-2 2.6 0 2.4 2 5 2 2.5 0 2.5-2 5-2 1.3 0 1.9.5 2.5 1",
        key: "2jd2cc"
      }],
      ["path", {
        d: "M2 18c.6.5 1.2 1 2.5 1 2.5 0 2.5-2 5-2 2.6 0 2.4 2 5 2 2.5 0 2.5-2 5-2 1.3 0 1.9.5 2.5 1",
        key: "rd2r6e"
      }]
    ]);
    var s = e.i(83343);
    e.s(["f", 0, function() {
      let e = (0, s.useCopy)();
      return (0, t.jsxs)(r.default, {
        className: "brand",
        href: "/",
        "aria-label": e.brand.home,
        children: [(0, t.jsx)(a, {
          size: 25,
          strokeWidth: 2
        }), (0, t.jsxs)("span", {
          children: [e.brand.name, (0, t.jsx)("span", {
            className: "brand-dot",
            children: "."
          })]
        })]
      })
    }], 48863);
    let i = (0, n.f)("play", [
      ["path", {
        d: "M5 5a2 2 0 0 1 3.008-1.728l11.997 6.998a2 2 0 0 1 .003 3.458l-12 7A2 2 0 0 1 5 19z",
        key: "10ikf1"
      }]
    ]);
    e.s(["f", 0, i], 31343)
  },
  86587, e => {
    e.v({
      actions: "XuTGRG_actions",
      appear: "XuTGRG_appear",
      copy: "XuTGRG_copy",
      dialog: "XuTGRG_dialog",
      error: "XuTGRG_error",
      language: "XuTGRG_language",
      launch: "XuTGRG_launch",
      screen: "XuTGRG_screen",
      topline: "XuTGRG_topline",
      video: "XuTGRG_video"
    })
  },
  38482, 54283, e => {
    "use strict";
    var t = e.i(43476),
      r = e.i(71645),
      n = e.i(72520),
      a = e.i(43531),
      s = e.i(78583),
      i = e.i(95242);
    let o = (0, e.i(75254).f)("pencil-line", [
      ["path", {
        d: "M13 21h8",
        key: "1jsn5i"
      }],
      ["path", {
        d: "m15 5 4 4",
        key: "1mk7zo"
      }],
      ["path", {
        d: "M21.174 6.812a1 1 0 0 0-3.986-3.987L3.842 16.174a2 2 0 0 0-.5.83l-1.321 4.352a.5.5 0 0 0 .623.622l4.353-1.32a2 2 0 0 0 .83-.497z",
        key: "1a8usu"
      }]
    ]);
    var l = e.i(82373);
    let c = "u" > typeof Intl && "Segmenter" in Intl ? new Intl.Segmenter("zh", {
        granularity: "word"
      }) : null,
      u = /^[\s\p{P}\p{S}]+$/u;

    function d(e) {
      let t = [];
      for (let r of e) {
        let e = t[t.length - 1];
        if (e && u.test(r.word)) {
          e.word += r.word, e.end = r.end;
          continue
        }
        u.test(r.word) || t.push({
          ...r
        })
      }
      return t
    }

    function h(e) {
      let t, r = String(e ?? "");
      if (!r.trim()) return [];
      let n = [];
      if (c) {
        for (let e of c.segment(r)) {
          let t = e.segment;
          t && n.push({
            word: t,
            start: e.index,
            end: e.index + t.length
          })
        }
        return d(n)
      }
      let a = /[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]|[A-Za-z0-9'’]+|\s+|[^\s]/g;
      for (; t = a.exec(r);) n.push({
        word: t[0],
        start: t.index,
        end: t.index + t[0].length
      });
      return d(n)
    }
    e.s(["k", 0, function(e, t) {
      let r = 0,
        n = e.length - 1,
        a = 0;
      for (; r <= n;) {
        let s = r + n >> 1;
        e[s].start <= t ? (a = s, r = s + 1) : n = s - 1
      }
      return a
    }, "L", 0, h], 54283);
    var f = e.i(83343);

    function p(e) {
      let n = (0, r.useRef)(null),
        a = (0, r.useRef)(e),
        s = (0, r.useRef)(null);
      return (0, r.useEffect)(() => {
        a.current = e, s.current?.()
      }, [e]), (0, r.useEffect)(() => {
        let e = n.current,
          t = e?.getContext("2d");
        if (!e || !t) return;
        let r = window.matchMedia("(prefers-reduced-motion: reduce)"),
          i = 0,
          o = !1,
          l = !0,
          c = 0,
          u = 0,
          d = 0,
          h = 0,
          f = -1,
          p = -1,
          m = "ready",
          g = 0,
          y = -1e4,
          v = -1e4,
          x = 0,
          b = n => {
            if (i = 0, o || !l || document.hidden) return;
            let s = a.current,
              k = r.matches;
            f !== s.run && (f = s.run, g = n, x = d, p = s.heard, y = -1e4), s.heard !== p && (y = n, p = s
              .heard), s.phase !== m && ("complete" === s.phase && (v = n), m = s.phase);
            let M = "speaking" === s.phase || "connecting" === s.phase,
              w = "complete" === s.phase && n - v < 800,
              j = h ? Math.min(.04, (n - h) / 1e3) : 0;
            h = n, M && !k && (d += j * ("connecting" === s.phase ? .35 : 1));
            let E = k ? 0 : d,
              S = M && !k ? Math.max(0, 1 - (n - y) / 400) : 0,
              N = "complete" === s.phase ? k ? 1 : Math.min(1, (n - v) / 800) : 0,
              C = s.revised && M && !k ? Math.max(0, 1 - (n - g) / 900) : 0,
              R = "stopped" === s.phase || "error" === s.phase,
              L = Math.min(c / 500, u / 190),
              $ = .5 * c,
              P = .5 * u;
            t.clearRect(0, 0, c, u);
            let T = R ? ["#d8a5b7", "#a78098"] : s.revised ? ["#f3bfcd", "#c9adf2"] : "bloom" === s.style ? [
                "#9de4d4", "#bdb4ff"
              ] : "ribbon" === s.style ? ["#f6c5a1", "#ed91b3"] : ["#c7b0ef", "#b7d5ec"],
              A = (e, t, r) => {
                let n = .22 * E + .35 * !!s.revised,
                  a = e * Math.cos(n) + r * Math.sin(n),
                  i = r * Math.cos(n) - e * Math.sin(n),
                  o = 520 / (520 + i);
                return {
                  x: $ + a * L * o,
                  y: P + (t + .12 * i) * L * o,
                  depth: o
                }
              };
            t.save(), t.translate($, .9 * u), t.scale(1, .14);
            let z = t.createRadialGradient(0, 0, 0, 0, 0, 140 * L);
            z.addColorStop(0, "#bfa3f524"), z.addColorStop(1, "#bfa3f500"), t.fillStyle = z, t.beginPath(), t
              .arc(0, 0, 140 * L, 0, 2 * Math.PI), t.fill(), t.restore();
            for (let e = 0; e < 19; e++) {
              t.beginPath();
              let r = e / 18;
              for (let e = 0; e <= 86; e++) {
                let n, a, i, o = e / 86,
                  l = o * Math.PI * 2,
                  c = 1 + .07 * S + .13 * C + .1 * N;
                if ("orbit" === s.style) {
                  let e = (88 + 34 * r) * c,
                    t = 1.5 * r + .32;
                  n = Math.cos(l) * e, a = Math.sin(l) * e * Math.sin(t) * .51, i = Math.sin(l) * e * Math.cos(
                    t), a += Math.sin(3 * l + 1.4 * E + 4 * r) * (M ? 7 + 7 * S : 2)
                } else if ("ribbon" === s.style) {
                  n = (o - .5) * 330 * c;
                  let e = Math.sin(o * Math.PI) ** 1.4,
                    t = o * Math.PI * 3 + .9 * E + .65 * r,
                    s = (24 + 35 * r) * e * c;
                  a = Math.sin(t) * s, i = Math.cos(t) * s + (r - .5) * 28
                } else {
                  let e = (53 + Math.cos(5 * l + .38 * E) * (15 + 16 * r) + 34 * r) * c;
                  n = Math.cos(l) * e, a = Math.sin(l) * e * .55, i = 34 * Math.sin(5 * l + 3 * r + .6 * E)
                }
                C && (i += Math.sin(l + x) * C * 23);
                let u = A(n, a, i);
                0 === e ? t.moveTo(u.x, u.y) : t.lineTo(u.x, u.y)
              }
              t.strokeStyle = T[e % 2], t.globalAlpha = .14 + .52 * r, t.lineWidth = (e % 6 == 0 ? 1.35 : .65) *
                Math.max(.7, L), t.stroke()
            }
            t.globalAlpha = 1;
            let _ = s.text.trim().split(/\s+/).filter(Boolean),
              I = _[Math.max(0, Math.min(_.length - 1, s.heard - 1))] ?? "",
              O = "error" === s.phase ? "!" : R ? "Ⅱ" : "complete" === s.phase ? "✓" : s.heard ? I : "";
            if (O && (t.font = `500 ${Math.max(16,24*L)}px Arial`, t.textAlign = "center", t.textBaseline =
                "middle", t.shadowColor = "#272234", t.shadowBlur = 12, t.fillStyle = R ? "#f4c1ce" : "#f7f1ff",
                t.fillText(O, $, P, Math.min(.36 * c, 180)), t.shadowBlur = 0), M && !k)
              for (let e = 0; e < 12; e++) {
                let r = .8 * E + 2.399 * e,
                  n = A(Math.cos(r) * (137 + e % 3 * 8), 52 * Math.sin(1.2 * r), 70 * Math.sin(r));
                t.beginPath(), t.arc(n.x, n.y, (e % 3 == 0 ? 1.7 : .8) * L, 0, 2 * Math.PI), t.globalAlpha =
                  .3 + (Math.sin(2 * E + e) + 1) * .25, t.fillStyle = T[e % 2], t.fill()
              }
            t.globalAlpha = 1, e.dataset.phase = s.phase, e.dataset.motion = k ? "reduced" : "expressive", (M ||
              w) && !k && (i = requestAnimationFrame(b))
          },
          k = () => {
            i || o || !l || document.hidden || (i = requestAnimationFrame(b))
          },
          M = () => {
            let r = e.getBoundingClientRect(),
              n = Math.min(window.devicePixelRatio || 1, 2);
            c = Math.max(1, r.width), u = Math.max(1, r.height), e.width = Math.round(c * n), e.height = Math
              .round(u * n), t.setTransform(n, 0, 0, n, 0, 0), k()
          },
          w = new ResizeObserver(M);
        w.observe(e);
        let j = new IntersectionObserver(e => {
          l = e[0].isIntersecting, h = 0, l ? k() : (cancelAnimationFrame(i), i = 0)
        });
        j.observe(e);
        let E = () => {
          h = 0, document.hidden ? (cancelAnimationFrame(i), i = 0) : k()
        };
        return document.addEventListener("visibilitychange", E), r.addEventListener("change", k), s.current = k,
          M(), () => {
            o = !0, cancelAnimationFrame(i), s.current = null, w.disconnect(), j.disconnect(), document
              .removeEventListener("visibilitychange", E), r.removeEventListener("change", k)
          }
      }, []), (0, t.jsx)("canvas", {
        ref: n,
        className: "voice-sculpture",
        "aria-hidden": "true",
        "data-style": e.style
      })
    }

    function m({
      active: e = !1
    }) {
      return (0, t.jsx)("svg", {
        className: `voice-ribbon ${e?"active":""}`,
        viewBox: "0 0 600 130",
        preserveAspectRatio: "none",
        fill: "none",
        "aria-hidden": "true",
        children: Array.from({
          length: 13
        }, (e, r) => {
          let n = Array.from({
            length: 101
          }, (e, t) => {
            let n = Math.sin(Math.PI * t / 100) ** 2,
              a = 65 + Math.sin(t / 10 + .22 * r) * n * (14 + 3.1 * r);
            return `${t?"L":"M"}${6*t},${a.toFixed(2)}`
          }).join(" ");
          return (0, t.jsx)("path", {
            d: n,
            stroke: r < 6 ? "#b6a3ff" : "#f4b5c5",
            strokeWidth: "1.5",
            opacity: .3 + .045 * r,
            style: {
              animationDelay: `${45*r}ms`
            }
          }, r)
        })
      })
    }
    e.s(["f", 0, function({
      text: e,
      previousText: c = "",
      heard: u,
      phase: d,
      run: g,
      compact: y = !1,
      sculpture: v = "calm",
      sourceElement: x
    }) {
      let b = (0, f.useCopy)(),
        k = (0, r.useRef)(null),
        M = (0, r.useRef)(null),
        w = (0, r.useRef)([]),
        j = (0, r.useRef)([]),
        E = (0, r.useRef)(new Set),
        S = (0, r.useRef)({
          run: -1,
          count: 0
        }),
        N = (0, r.useMemo)(() => h(e).map(e => e.word), [e]),
        C = (0, r.useMemo)(() => (function(e, t) {
          let r = h(e).map(e => e.word),
            n = h(t).map(e => e.word);
          if (!r.length) return new Set;
          let a = Array.from({
            length: r.length + 1
          }, () => new Uint16Array(n.length + 1));
          for (let e = r.length - 1; e >= 0; e--)
            for (let t = n.length - 1; t >= 0; t--) a[e][t] = r[e] === n[t] ? a[e + 1][t + 1] + 1 : Math
              .max(a[e + 1][t], a[e][t + 1]);
          let s = new Set,
            i = 0,
            o = 0;
          for (; i < r.length && o < n.length;) r[i] === n[o] ? (s.add(o), i++, o++) : a[i + 1][o] >= a[i]
            [o + 1] ? i++ : o++;
          return new Set(n.map((e, t) => t).filter(e => !s.has(e)))
        })(c, e), [c, e]),
        R = !!(c && c !== e),
        L = Math.min(N.length, Math.max(0, u)),
        $ = (0, r.useCallback)(() => {
          E.current.forEach(e => e.cancel()), E.current.clear(), M.current?.replaceChildren()
        }, []);
      return (0, r.useEffect)(() => {
        let e = k.current;
        if (!e) return;
        let t = () => {
            E.current.forEach(e => e.cancel()), E.current.clear(), M.current?.replaceChildren()
          },
          r = () => {
            e.dataset.hidden = String(document.hidden), document.hidden && t()
          },
          n = new IntersectionObserver(r => {
            e.dataset.visible = String(r[0].isIntersecting), r[0].isIntersecting || t()
          });
        n.observe(e);
        let a = new ResizeObserver(t);
        a.observe(e);
        let s = window.matchMedia("(prefers-reduced-motion: reduce)");
        return s.addEventListener("change", t), document.addEventListener("visibilitychange", r), () => {
          t(), a.disconnect(), n.disconnect(), s.removeEventListener("change", t), document
            .removeEventListener("visibilitychange", r)
        }
      }, []), (0, r.useEffect)(() => {
        var e;
        let t, r;
        if (S.current.run !== g && ($(), S.current = {
            run: g,
            count: 0
          }), "speaking" !== d || !y && "calm" === v || document.hidden || window.matchMedia(
            "(prefers-reduced-motion: reduce)").matches) {
          $(), S.current.count = L;
          return
        }
        let n = (e = S.current.count, r = Math.max(0, Math.floor(e), (t = Math.min(N.length, Math.max(0,
          Math.floor(L)))) - 5), t <= r ? [] : Array.from({
          length: t - r
        }, (e, t) => r + t));
        S.current.count = L;
        let a = k.current?.getBoundingClientRect();
        a && M.current && n.forEach((e, t) => {
          let r = j.current[e],
            n = w.current[e];
          if (!r) return;
          let s = r.getBoundingClientRect(),
            i = n?.getBoundingClientRect() ?? x?.current?.getBoundingClientRect();
          if (s.top < 0 || s.bottom > window.innerHeight) return;
          let o = i && i.top > 0 && 350 > Math.abs(i.top - s.top),
            l = i && o ? (n ? i.left : i.right - 70) - a.left : 12,
            c = i && o ? (n ? i.top : i.top + 90) - a.top : s.top - a.top + 45,
            u = s.left - a.left,
            d = s.top - a.top,
            h = document.createElement("span");
          h.className = "word-flight", h.textContent = N[e], M.current.appendChild(h);
          let f = h.animate([{
            transform: `translate(${l}px,${c}px) scale(.82)`,
            opacity: 0
          }, {
            opacity: .95,
            offset: .16
          }, {
            transform: `translate(${(l+u)/2}px,${Math.min(c,d)-28}px) scale(1)`,
            opacity: .9,
            offset: .55
          }, {
            transform: `translate(${u}px,${d}px) scale(.88)`,
            opacity: 0
          }], {
            duration: 620,
            delay: 32 * t,
            easing: "cubic-bezier(.22,.65,.25,1)",
            fill: "both"
          });
          E.current.add(f);
          let p = () => {
            E.current.delete(f), h.remove()
          };
          f.onfinish = p, f.oncancel = p
        })
      }, [g, L, d, N, x, $, y, v]), (0, t.jsxs)("div", {
        ref: k,
        className: `speech-scene ${y?"compact-scene":""}`,
        "data-phase": d,
        "data-revised": R,
        "data-calm": !y && "calm" === v,
        children: [!y && (0, t.jsxs)("div", {
          className: "source-document",
          children: [(0, t.jsxs)("div", {
            className: "document-heading",
            children: [(0, t.jsxs)("span", {
              children: [(0, t.jsx)(s.f, {
                size: 16
              }), R ? b.scene.revisedMessage : b.scene.yourMessage]
            }), (0, t.jsx)("span", {
              children: R ? "02" : "01"
            })]
          }), R && (0, t.jsxs)("div", {
            className: "previous-thought",
            children: [(0, t.jsx)("span", {
              children: b.scene.previousThought
            }), (0, t.jsx)("p", {
              children: c
            })]
          }), (0, t.jsx)("p", {
            className: "source-sentence",
            children: N.map((e, r) => (0, t.jsx)("span", {
              ref: e => {
                w.current[r] = e
              },
              className: `${C.has(r)?"revised-word":""} ${r===L-1&&"speaking"===d?"source-active":""}`,
              style: {
                animationDelay: `${24*Math.min(r,10)}ms`
              },
              children: e
            }, r))
          }), (0, t.jsxs)("div", {
            className: "document-footer",
            children: [(0, t.jsx)(o, {
              size: 14
            }), (0, t.jsx)("span", {
              children: R ? b.scene.footerRevised : b.scene.footerSame
            })]
          })]
        }, `source-${g}`), !y && (0, t.jsxs)("div", {
          className: "speech-bridge",
          "aria-hidden": "true",
          children: [(0, t.jsx)("span", {}), (0, t.jsx)(n.f, {
            size: 19
          }), (0, t.jsx)("span", {})]
        }), (0, t.jsxs)("div", {
          className: "spoken-document",
          children: [(0, t.jsxs)("div", {
            className: "spoken-heading",
            children: [(0, t.jsxs)("span", {
              children: [(0, t.jsx)(l.f, {
                  size: 16
                }), "stopped" === d ? b.scene.stopped : "complete" === d ? b.scene
                .complete : "speaking" === d ? b.scene.becoming : "connecting" === d ?
                b.scene.connecting : b.scene.voice
              ]
            }), "stopped" === d ? (0, t.jsxs)("span", {
              className: "halt-stamp",
              children: [(0, t.jsx)(i.f, {
                size: 12
              }), "已停下"]
            }) : "complete" === d ? (0, t.jsx)(a.f, {
              size: 17
            }) : (0, t.jsx)("i", {
              className: "status-dot"
            })]
          }), y && R && (0, t.jsxs)("div", {
            className: "revision-receipt",
            children: [(0, t.jsx)(o, {
              size: 13
            }), b.scene.revisedReceipt, " ", (0, t.jsx)("span", {
              children: b.scene.changedWords(C.size)
            })]
          }), (0, t.jsx)("p", {
            className: "spoken-sentence",
            "aria-label": e || b.scene.readyLabel,
            children: N.length ? N.map((e, r) => (0, t.jsx)("span", {
              ref: e => {
                j.current[r] = e
              },
              "aria-hidden": "true",
              className: `speech-word ${r<L?"has-played":"awaiting-word"} ${r===L-1&&"speaking"===d?"current-word":""} ${C.has(r)&&R?"changed-word":""}`,
              "data-cut": "stopped" === d && r === Math.max(0, L - 1),
              children: e
            }, r)) : (0, t.jsxs)("span", {
              className: "scene-empty",
              children: [b.scene.emptyTitle, (0, t.jsx)("br", {}), (0, t.jsx)("strong", {
                children: b.scene.emptySub
              })]
            })
          }), (0, t.jsxs)("div", {
            className: `speech-track ${!y&&"calm"!==v?"sculpture-track":""}`,
            children: [y || "calm" === v ? (0, t.jsx)(m, {
              active: "speaking" === d
            }) : (0, t.jsx)(p, {
              style: v,
              phase: d,
              heard: L,
              text: e,
              run: g,
              revised: R
            }), (0, t.jsx)("span", {
              className: "speech-cut",
              "aria-hidden": "true",
              children: "Ⅱ"
            })]
          }), (0, t.jsxs)("div", {
            className: "speech-caption",
            children: [(0, t.jsx)("span", {
              children: "stopped" === d ? L ? b.scene.cutNote : b.scene.noTiming :
                "complete" === d ? b.scene.finishedNote : b.scene.timingNote
            }), (0, t.jsxs)("span", {
              children: [String(L).padStart(2, "0"), (0, t.jsxs)("i", {
                children: [" / ", String(N.length).padStart(2, "0")]
              })]
            })]
          })]
        }, `voice-${g}`), (0, t.jsx)("div", {
          ref: M,
          className: "word-flight-layer",
          "aria-hidden": "true"
        })]
      })
    }], 38482)
  },
  55527, 58105, 71997, 93539, e => {
    "use strict";
    let t = (e.i(47167)).default.env.NEXT_PUBLIC_BASE_PATH ?? "";

    function r(e) {
      let r = e.startsWith("/") ? e : `/${e}`;
      return `${t}${r}`
    }
    e.s(["f", 0, r], 55527);
    var n = e.i(71645),
      a = e.i(83343);
    e.s(["f", 0, function({
      zh: e,
      en: t
    }) {
      let {
        lang: r
      } = (0, a.useLang)();
      return (0, n.useEffect)(() => {
        document.title = "en" === r ? t : e
      }, [r, e, t]), null
    }], 58105);
    var s = e.i(43476),
      i = e.i(75254);
    let o = (0, i.f)("film", [
        ["rect", {
          width: "18",
          height: "18",
          x: "3",
          y: "3",
          rx: "2",
          key: "afitv7"
        }],
        ["path", {
          d: "M7 3v18",
          key: "bbkbws"
        }],
        ["path", {
          d: "M3 7.5h4",
          key: "zfgn84"
        }],
        ["path", {
          d: "M3 12h18",
          key: "1i2n21"
        }],
        ["path", {
          d: "M3 16.5h4",
          key: "1230mu"
        }],
        ["path", {
          d: "M17 3v18",
          key: "in4fa5"
        }],
        ["path", {
          d: "M17 7.5h4",
          key: "myr1c1"
        }],
        ["path", {
          d: "M17 16.5h4",
          key: "go4c1d"
        }]
      ]),
      l = (0, i.f)("languages", [
        ["path", {
          d: "m5 8 6 6",
          key: "1wu5hv"
        }],
        ["path", {
          d: "m4 14 6-6 2-3",
          key: "1k1g8d"
        }],
        ["path", {
          d: "M2 5h12",
          key: "or177f"
        }],
        ["path", {
          d: "M7 2h1",
          key: "1t2jsx"
        }],
        ["path", {
          d: "m22 22-5-10-5 10",
          key: "don7ne"
        }],
        ["path", {
          d: "M14 18h6",
          key: "1m8k6r"
        }]
      ]);
    var c = e.i(31343),
      u = e.i(86587);
    let d = "xuyu.intro.seen",
      h = {
        zh: {
          launch: "观看项目短片",
          title: "有些话，值得等一等",
          description: "听清对方的问题，理顺自己的话，然后按自己的节奏说出来。",
          watch: "观看短片",
          skip: "跳过，进入网站",
          continue: "进入网站",
          otherLanguage: "English",
          switchLanguage: "Switch to English",
          video: "续语传心项目短片",
          captions: "中文字幕",
          unavailable: "短片暂时无法播放。可以重试，或直接进入网站。",
          retry: "重试播放"
        },
        en: {
          launch: "Watch the intro",
          title: "Your words are worth the wait",
          description: "Hear the question, find the words you mean, and speak at your own pace.",
          watch: "Play film",
          skip: "Skip to site",
          continue: "Continue to site",
          otherLanguage: "中文",
          switchLanguage: "切换为中文",
          video: "Xuyu introduction film",
          captions: "English captions",
          unavailable: "The film couldn’t play. Try again or continue to the site.",
          retry: "Try again"
        }
      };
    e.s(["f", 0, function() {
      let {
        lang: e,
        ready: t,
        toggle: i
      } = (0, a.useLang)(), f = h[e], p = (0, n.useId)(), m = (0, n.useId)(), g = (0, n.useRef)(null), y = (0,
          n.useRef)(null), v = (0, n.useRef)(null), x = (0, n.useRef)(!1), [b, k] = (0, n.useState)("choose"),
        M = `/intro/xuyu-${e}`, w = (0, n.useCallback)(() => {
          let e = g.current;
          e && !e.open && (e.showModal(), y.current?.focus({
            preventScroll: !0
          }))
        }, []);
      return (0, n.useEffect)(() => {
        if (t && !x.current) {
          try {
            x.current = "1" === sessionStorage.getItem(d)
          } catch {}
          x.current || w()
        }
      }, [w, t]), (0, s.jsxs)(s.Fragment, {
        children: [(0, s.jsxs)("button", {
          className: u.default.launch,
          type: "button",
          "aria-haspopup": "dialog",
          onClick: w,
          children: [(0, s.jsx)(o, {
            size: 17,
            "aria-hidden": "true"
          }), f.launch]
        }), (0, s.jsxs)("dialog", {
          className: u.default.dialog,
          ref: g,
          "aria-labelledby": p,
          "aria-describedby": m,
          onClose: function() {
            let e = v.current;
            e?.pause(), e && e.readyState > 0 && (e.currentTime = 0), x.current = !0;
            try {
              sessionStorage.setItem(d, "1")
            } catch {}
            k("choose")
          },
          children: [(0, s.jsxs)("div", {
            className: u.default.copy,
            children: [(0, s.jsxs)("div", {
              className: u.default.topline,
              children: [(0, s.jsx)(o, {
                size: 23,
                "aria-hidden": "true"
              }), (0, s.jsxs)("button", {
                className: u.default.language,
                type: "button",
                "aria-label": f.switchLanguage,
                onClick: () => {
                  v.current?.pause(), k("choose"), i()
                },
                children: [(0, s.jsx)(l, {
                  size: 17,
                  "aria-hidden": "true"
                }), f.otherLanguage]
              })]
            }), (0, s.jsx)("h2", {
              id: p,
              children: f.title
            }), (0, s.jsx)("p", {
              id: m,
              children: f.description
            }), "error" === b && (0, s.jsx)("p", {
              className: u.default.error,
              role: "alert",
              children: f.unavailable
            }), (0, s.jsxs)("div", {
              className: u.default.actions,
              children: ["play" !== b && (0, s.jsxs)("button", {
                ref: y,
                type: "button",
                className: "button primary",
                onClick: function() {
                  let e = v.current;
                  e && ("error" === b && e.load(), k("play"), e.focus({
                    preventScroll: !0
                  }), e.play().catch(t => {
                    t instanceof DOMException && "AbortError" === t
                      .name || g.current?.open && v.current === e && k(
                        "error")
                  }))
                },
                children: [(0, s.jsx)(c.f, {
                  size: 17,
                  "aria-hidden": "true"
                }), "error" === b ? f.retry : f.watch]
              }), (0, s.jsx)("button", {
                type: "button",
                className: "button",
                onClick: () => g.current?.close(),
                children: "choose" === b ? f.skip : f.continue
              })]
            })]
          }), (0, s.jsx)("div", {
            className: u.default.screen,
            children: (0, s.jsx)("video", {
              className: u.default.video,
              ref: v,
              src: r(`${M}.mp4`),
              poster: r(`${M}.webp`),
              "aria-label": f.video,
              preload: "none",
              playsInline: !0,
              controls: "play" === b,
              tabIndex: "play" === b ? 0 : -1,
              onError: () => {
                g.current?.open && "play" === b && k("error")
              },
              children: (0, s.jsx)("track", {
                kind: "captions",
                src: r(`${M}.vtt`),
                srcLang: e,
                label: f.captions
              })
            }, e)
          })]
        })]
      })
    }], 71997);
    let f = (0, i.f)("moon", [
        ["path", {
          d: "M20.985 12.486a9 9 0 1 1-9.473-9.472c.405-.022.617.46.402.803a6 6 0 0 0 8.268 8.268c.344-.215.825-.004.803.401",
          key: "kfwtm"
        }]
      ]),
      p = (0, i.f)("sun", [
        ["circle", {
          cx: "12",
          cy: "12",
          r: "4",
          key: "4exip2"
        }],
        ["path", {
          d: "M12 2v2",
          key: "tus03m"
        }],
        ["path", {
          d: "M12 20v2",
          key: "1lh1kg"
        }],
        ["path", {
          d: "m4.93 4.93 1.41 1.41",
          key: "149t6j"
        }],
        ["path", {
          d: "m17.66 17.66 1.41 1.41",
          key: "ptbguv"
        }],
        ["path", {
          d: "M2 12h2",
          key: "1t8f8n"
        }],
        ["path", {
          d: "M20 12h2",
          key: "1q8mjw"
        }],
        ["path", {
          d: "m6.34 17.66-1.41 1.41",
          key: "1m8zz5"
        }],
        ["path", {
          d: "m19.07 4.93-1.41 1.41",
          key: "1shlcs"
        }]
      ]),
      m = "xuyu:theme";

    function g(e) {
      return window.addEventListener("storage", e), window.addEventListener(m, e), () => {
        window.removeEventListener("storage", e), window.removeEventListener(m, e)
      }
    }

    function y() {
      return "dark" === document.documentElement.dataset.theme ? "dark" : "light"
    }

    function v() {
      return "light"
    }
    e.s(["f", 0, function({
      className: e
    }) {
      let t = (0, n.useSyncExternalStore)(g, y, v),
        {
          lang: r
        } = (0, a.useLang)(),
        i = "dark" === t ? "light" : "dark",
        o = "zh" === r ? `切换到${"dark"===i?"暗色":"亮色"}模式` : `Switch to ${i} mode`;
      return (0, s.jsxs)("button", {
        type: "button",
        className: e ?? "icon-button theme-toggle",
        onClick: function() {
          document.documentElement.dataset.theme = i, document.documentElement.style.colorScheme = i;
          try {
            localStorage.setItem("xuyu.theme", i)
          } catch {}
          window.dispatchEvent(new Event(m))
        },
        "aria-label": o,
        "aria-pressed": "dark" === t,
        title: o,
        children: ["dark" === t ? (0, s.jsx)(p, {
          size: 18
        }) : (0, s.jsx)(f, {
          size: 18
        }), (0, s.jsx)("span", {
          children: "zh" === r ? "dark" === i ? "暗色" : "亮色" : "dark" === i ? "Dark" : "Light"
        })]
      })
    }], 93539)
  },
  75254, e => {
    "use strict";
    var t = e.i(71645);
    let r = e => {
        let t = e.replace(/^([A-Z])|[\s-_]+(\w)/g, (e, t, r) => r ? r.toUpperCase() : t.toLowerCase());
        return t.charAt(0).toUpperCase() + t.slice(1)
      },
      n = (...e) => e.filter((e, t, r) => !!e && "" !== e.trim() && r.indexOf(e) === t).join(" ").trim();
    var a = {
      xmlns: "http://www.w3.org/2000/svg",
      width: 24,
      height: 24,
      viewBox: "0 0 24 24",
      fill: "none",
      stroke: "currentColor",
      strokeWidth: 2,
      strokeLinecap: "round",
      strokeLinejoin: "round"
    };
    let s = (0, t.forwardRef)(({
      color: e = "currentColor",
      size: r = 24,
      strokeWidth: s = 2,
      absoluteStrokeWidth: i,
      className: o = "",
      children: l,
      iconNode: c,
      ...u
    }, d) => (0, t.createElement)("svg", {
      ref: d,
      ...a,
      width: r,
      height: r,
      stroke: e,
      strokeWidth: i ? 24 * Number(s) / Number(r) : s,
      className: n("lucide", o),
      ...!l && !(e => {
        for (let t in e)
          if (t.startsWith("aria-") || "role" === t || "title" === t) return !0
      })(u) && {
        "aria-hidden": "true"
      },
      ...u
    }, [...c.map(([e, r]) => (0, t.createElement)(e, r)), ...Array.isArray(l) ? l : [l]]));
    e.s(["f", 0, (e, a) => {
      let i = (0, t.forwardRef)(({
        className: i,
        ...o
      }, l) => (0, t.createElement)(s, {
        ref: l,
        iconNode: a,
        className: n(`lucide-${r(e).replace(/([a-z0-9])([A-Z])/g,"$1-$2").toLowerCase()}`,
          `lucide-${e}`, i),
        ...o
      }));
      return i.displayName = r(e), i
    }], 75254)
  },
  72520, e => {
    "use strict";
    let t = (0, e.i(75254).f)("arrow-right", [
      ["path", {
        d: "M5 12h14",
        key: "1ays0h"
      }],
      ["path", {
        d: "m12 5 7 7-7 7",
        key: "xquz4c"
      }]
    ]);
    e.s(["f", 0, t], 72520)
  },
  15057, 71930, 43531, 86536, e => {
    "use strict";
    var t = e.i(75254);
    let r = (0, t.f)("arrow-up-right", [
      ["path", {
        d: "M7 7h10v10",
        key: "1tivn9"
      }],
      ["path", {
        d: "M7 17 17 7",
        key: "1vkiza"
      }]
    ]);
    e.s(["f", 0, r], 15057);
    let n = (0, t.f)("bookmark", [
      ["path", {
        d: "m19 21-7-4-7 4V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2v16z",
        key: "1fy3hk"
      }]
    ]);
    e.s(["f", 0, n], 71930);
    let a = (0, t.f)("check", [
      ["path", {
        d: "M20 6 9 17l-5-5",
        key: "1gmf2c"
      }]
    ]);
    e.s(["f", 0, a], 43531);
    let s = (0, t.f)("eye", [
      ["path", {
        d: "M2.062 12.348a1 1 0 0 1 0-.696 10.75 10.75 0 0 1 19.876 0 1 1 0 0 1 0 .696 10.75 10.75 0 0 1-19.876 0",
        key: "1nclc0"
      }],
      ["circle", {
        cx: "12",
        cy: "12",
        r: "3",
        key: "1v7zrd"
      }]
    ]);
    e.s(["f", 0, s], 86536)
  },
  78583, e => {
    "use strict";
    let t = (0, e.i(75254).f)("file-text", [
      ["path", {
        d: "M6 22a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h8a2.4 2.4 0 0 1 1.704.706l3.588 3.588A2.4 2.4 0 0 1 20 8v12a2 2 0 0 1-2 2z",
        key: "1oefj6"
      }],
      ["path", {
        d: "M14 2v5a1 1 0 0 0 1 1h5",
        key: "wfsgrz"
      }],
      ["path", {
        d: "M10 9H8",
        key: "b1mrlr"
      }],
      ["path", {
        d: "M16 13H8",
        key: "t4e002"
      }],
      ["path", {
        d: "M16 17H8",
        key: "z1uh3a"
      }]
    ]);
    e.s(["f", 0, t], 78583)
  },
  95242, e => {
    "use strict";
    let t = (0, e.i(75254).f)("pause", [
      ["rect", {
        x: "14",
        y: "3",
        width: "5",
        height: "18",
        rx: "1",
        key: "kaeet6"
      }],
      ["rect", {
        x: "5",
        y: "3",
        width: "5",
        height: "18",
        rx: "1",
        key: "1wsw3u"
      }]
    ]);
    e.s(["f", 0, t], 95242)
  },
  67240, 52044, e => {
    "use strict";
    var t = e.i(75254);
    let r = (0, t.f)("rotate-ccw", [
      ["path", {
        d: "M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8",
        key: "1357e3"
      }],
      ["path", {
        d: "M3 3v5h5",
        key: "1xhq8a"
      }]
    ]);
    e.s(["f", 0, r], 67240);
    let n = (0, t.f)("square", [
      ["rect", {
        width: "18",
        height: "18",
        x: "3",
        y: "3",
        rx: "2",
        key: "afitv7"
      }]
    ]);
    e.s(["f", 0, n], 52044)
  },
  82373, e => {
    "use strict";
    let t = (0, e.i(75254).f)("volume-2", [
      ["path", {
        d: "M11 4.702a.705.705 0 0 0-1.203-.498L6.413 7.587A1.4 1.4 0 0 1 5.416 8H3a1 1 0 0 0-1 1v6a1 1 0 0 0 1 1h2.416a1.4 1.4 0 0 1 .997.413l3.383 3.384A.705.705 0 0 0 11 19.298z",
        key: "uqj9uw"
      }],
      ["path", {
        d: "M16 9a5 5 0 0 1 0 6",
        key: "1q6k2b"
      }],
      ["path", {
        d: "M19.364 18.364a9 9 0 0 0 0-12.728",
        key: "ijwkga"
      }]
    ]);
    e.s(["f", 0, t], 82373)
  },
  22016, (e, t, r) => {
    "use strict";
    e.i(47167), Object.defineProperty(r, "__esModule", {
      value: !0
    });
    var n = {
      default: function() {
        return y
      },
      useLinkStatus: function() {
        return x
      }
    };
    for (var a in n) Object.defineProperty(r, a, {
      enumerable: !0,
      get: n[a]
    });
    let s = e.r(90809),
      i = e.r(43476),
      o = s._(e.r(71645)),
      l = e.r(95057),
      c = e.r(8372),
      u = e.r(18581),
      d = e.r(18967),
      h = e.r(5550),
      f = e.r(88540),
      p = e.r(91949),
      m = e.r(73668),
      g = e.r(9396);

    function y(t) {
      var r;
      let n, a, s, [y, x] = (0, o.useOptimistic)(p.IDLE_LINK_STATUS),
        b = (0, o.useRef)(null),
        {
          href: k,
          as: M,
          children: w,
          prefetch: j = null,
          passHref: E,
          replace: S,
          shallow: N,
          scroll: C,
          onClick: R,
          onMouseEnter: L,
          onTouchStart: $,
          legacyBehavior: P = !1,
          onNavigate: T,
          transitionTypes: A,
          ref: z,
          unstable_dynamicOnHover: _,
          ...I
        } = t;
      n = w, P && ("string" == typeof n || "number" == typeof n) && (n = (0, i.jsx)("a", {
        children: n
      }));
      let O = o.default.useContext(c.AppRouterContext),
        B = !1 !== j,
        G = !1 === j ? "none" : !0 === j ? "full" : "auto",
        U = "none" !== G ? "auto" === G ? g.FetchStrategy.PPR : g.FetchStrategy.Full : g.FetchStrategy.PPR,
        F = "string" == typeof(r = M || k) ? r : (0, l.formatUrl)(r);
      if (P) {
        if (n?.$$typeof === Symbol.for("react.lazy")) throw Error(
          "`<Link legacyBehavior>` received a direct child that is either a Server Component, or JSX that was loaded with React.lazy(). This is not supported. Either remove legacyBehavior, or make the direct child a Client Component that renders the Link's `<a>` tag."
          );
        a = o.default.Children.only(n)
      }
      let X = P ? a && "object" == typeof a && a.ref : z,
        D, W = o.default.useCallback(e => (null !== O && (b.current = (0, p.mountLinkInstance)(e, F, O, U, B, x,
          D)), () => {
            b.current && ((0, p.unmountLinkForCurrentNavigation)(b.current), b.current = null), (0, p
              .unmountPrefetchableInstance)(e)
          }), [B, F, O, U, x, D]),
        q = {
          ref: (0, u.useMergedRef)(W, X),
          onClick(t) {
            P || "function" != typeof R || R(t), P && a.props && "function" == typeof a.props.onClick && a.props
              .onClick(t), !O || t.defaultPrevented || function(t, r, n, a, s, i, o, l = "none") {
                if ("u" > typeof window) {
                  let c, {
                    nodeName: u
                  } = t.currentTarget;
                  if ("A" === u.toUpperCase() && ((c = t.currentTarget.getAttribute("target")) && "_self" !== c || t
                      .metaKey || t.ctrlKey || t.shiftKey || t.altKey || t.nativeEvent && 2 === t.nativeEvent.which
                      ) || t.currentTarget.hasAttribute("download")) return;
                  if (!(0, m.isLocalURL)(r)) {
                    a && (t.preventDefault(), location.replace(r));
                    return
                  }
                  if (t.preventDefault(), i) {
                    let e = !1;
                    if (i({
                        preventDefault: () => {
                          e = !0
                        }
                      }), e) return
                  }
                  let {
                    navigate: d
                  } = e.r(32916);
                  d(r, a ? "replace" : "push", !1 === s ? f.ScrollBehavior.NoScroll : f.ScrollBehavior.Default, n
                    .current, o, l)
                }
              }(t, F, b, S, C, T, A, G)
          },
          onMouseEnter(e) {
            P || "function" != typeof L || L(e), P && a.props && "function" == typeof a.props.onMouseEnter && a
              .props.onMouseEnter(e), O && B && (0, p.onNavigationIntent)(e.currentTarget, !0 === _)
          },
          onTouchStart: function(e) {
            P || "function" != typeof $ || $(e), P && a.props && "function" == typeof a.props.onTouchStart && a
              .props.onTouchStart(e), O && B && (0, p.onNavigationIntent)(e.currentTarget, !0 === _)
          }
        };
      return (0, d.isAbsoluteUrl)(F) ? q.href = F : P && !E && ("a" !== a.type || "href" in a.props) || (q.href = (
        0, h.addBasePath)(F)), s = P ? o.default.cloneElement(a, q) : (0, i.jsx)("a", {
        ...I,
        ...q,
        children: n
      }), (0, i.jsx)(v.Provider, {
        value: y,
        children: s
      })
    }
    let v = (0, o.createContext)(p.IDLE_LINK_STATUS),
      x = () => (0, o.useContext)(v);
    ("function" == typeof r.default || "object" == typeof r.default && null !== r.default) && void 0 === r.default
      .__esModule && (Object.defineProperty(r.default, "__esModule", {
        value: !0
      }), Object.assign(r.default, r), t.exports = r.default)
  },
  18581, (e, t, r) => {
    "use strict";
    Object.defineProperty(r, "__esModule", {
      value: !0
    }), Object.defineProperty(r, "useMergedRef", {
      enumerable: !0,
      get: function() {
        return a
      }
    });
    let n = e.r(71645);

    function a(e, t) {
      let r = (0, n.useRef)(null),
        a = (0, n.useRef)(null);
      return (0, n.useCallback)(n => {
        if (null === n) {
          let e = r.current;
          e && (r.current = null, e());
          let t = a.current;
          t && (a.current = null, t())
        } else e && (r.current = s(e, n)), t && (a.current = s(t, n))
      }, [e, t])
    }

    function s(e, t) {
      if ("function" != typeof e) return e.current = t, () => {
        e.current = null
      };
      {
        let r = e(t);
        return "function" == typeof r ? r : () => e(null)
      }
    }("function" == typeof r.default || "object" == typeof r.default && null !== r.default) && void 0 === r.default
      .__esModule && (Object.defineProperty(r.default, "__esModule", {
        value: !0
      }), Object.assign(r.default, r), t.exports = r.default)
  },
  95057, (e, t, r) => {
    "use strict";
    e.i(47167), Object.defineProperty(r, "__esModule", {
      value: !0
    });
    var n = {
      formatUrl: function() {
        return o
      },
      formatWithValidation: function() {
        return c
      },
      urlObjectKeys: function() {
        return l
      }
    };
    for (var a in n) Object.defineProperty(r, a, {
      enumerable: !0,
      get: n[a]
    });
    let s = e.r(90809)._(e.r(98183)),
      i = /https?|ftp|gopher|file/;

    function o(e) {
      let {
        auth: t,
        hostname: r
      } = e, n = e.protocol || "", a = e.pathname || "", o = e.hash || "", l = e.query || "", c = !1;
      t = t ? encodeURIComponent(t).replace(/%3A/i, ":") + "@" : "", e.host ? c = t + e.host : r && (c = t + (~r
        .indexOf(":") ? `[${r}]` : r), e.port && (c += ":" + e.port)), l && "object" == typeof l && (l = String(s
        .urlQueryToSearchParams(l)));
      let u = e.search || l && `?${l}` || "";
      return n && !n.endsWith(":") && (n += ":"), e.slashes || (!n || i.test(n)) && !1 !== c ? (c = "//" + (c ||
          ""), a && "/" !== a[0] && (a = "/" + a)) : c || (c = ""), o && "#" !== o[0] && (o = "#" + o), u && "?" !==
        u[0] && (u = "?" + u), a = a.replace(/[?#]/g, encodeURIComponent), u = u.replace("#", "%23"),
        `${n}${c}${a}${u}${o}`
    }
    let l = ["auth", "hash", "host", "hostname", "href", "path", "pathname", "port", "protocol", "query", "search",
      "slashes"
    ];

    function c(e) {
      return o(e)
    }
  },
  73668, (e, t, r) => {
    "use strict";
    Object.defineProperty(r, "__esModule", {
      value: !0
    }), Object.defineProperty(r, "isLocalURL", {
      enumerable: !0,
      get: function() {
        return s
      }
    });
    let n = e.r(18967),
      a = e.r(52817);

    function s(e) {
      if (!(0, n.isAbsoluteUrl)(e)) return !0;
      try {
        let t = (0, n.getLocationOrigin)(),
          r = new URL(e, t);
        return r.origin === t && (0, a.hasBasePath)(r.pathname)
      } catch (e) {
        return !1
      }
    }
  },
  18967, (e, t, r) => {
    "use strict";
    e.i(47167), Object.defineProperty(r, "__esModule", {
      value: !0
    });
    var n = {
      DecodeError: function() {
        return y
      },
      MiddlewareNotFoundError: function() {
        return k
      },
      MissingStaticPage: function() {
        return b
      },
      NormalizeError: function() {
        return v
      },
      PageNotFoundError: function() {
        return x
      },
      SP: function() {
        return m
      },
      ST: function() {
        return g
      },
      WEB_VITALS: function() {
        return s
      },
      execOnce: function() {
        return i
      },
      getDisplayName: function() {
        return d
      },
      getLocationOrigin: function() {
        return c
      },
      getURL: function() {
        return u
      },
      isAbsoluteUrl: function() {
        return l
      },
      isResSent: function() {
        return h
      },
      loadGetInitialProps: function() {
        return p
      },
      normalizeRepeatedSlashes: function() {
        return f
      },
      stringifyError: function() {
        return M
      }
    };
    for (var a in n) Object.defineProperty(r, a, {
      enumerable: !0,
      get: n[a]
    });
    let s = ["CLS", "FCP", "INP", "LCP", "TTFB"];

    function i(e) {
      let t, r = !1;
      return (...n) => (r || (r = !0, t = e(...n)), t)
    }
    let o = /^[a-zA-Z][a-zA-Z\d+\-.]*?:/,
      l = e => {
        let t = e.charCodeAt(0);
        return !!(t >= 65 && t <= 90 || t >= 97 && t <= 122) && o.test(e)
      };

    function c() {
      let {
        protocol: e,
        hostname: t,
        port: r
      } = window.location;
      return `${e}//${t}${r?":"+r:""}`
    }

    function u() {
      let {
        href: e
      } = window.location, t = c();
      return e.substring(t.length)
    }

    function d(e) {
      return "string" == typeof e ? e : e.displayName || e.name || "Unknown"
    }

    function h(e) {
      return e.finished || e.headersSent
    }

    function f(e) {
      let t = e.split("?");
      return t[0].replace(/\\/g, "/").replace(/\/\/+/g, "/") + (t[1] ? `?${t.slice(1).join("?")}` : "")
    }
    async function p(e, t) {
      let r = t.res || t.ctx && t.ctx.res;
      if (!e.getInitialProps) return t.ctx && t.Component ? {
        pageProps: await p(t.Component, t.ctx)
      } : {};
      let n = await e.getInitialProps(t);
      if (r && h(r)) return n;
      if (!n) throw Error(`"${d(e)}.getInitialProps()" should resolve to an object. But found "${n}" instead.`);
      return n
    }
    let m = "u" > typeof performance,
      g = m && ["mark", "measure", "getEntriesByName"].every(e => "function" == typeof performance[e]);
    class y extends Error {}
    class v extends Error {}
    class x extends Error {
      constructor(e) {
        super(), this.code = "ENOENT", this.name = "PageNotFoundError", this.message =
          `Cannot find module for page: ${e}`
      }
    }
    class b extends Error {
      constructor(e, t) {
        super(), this.message = `Failed to load static file for page: ${e} ${t}`
      }
    }
    class k extends Error {
      constructor() {
        super(), this.code = "ENOENT", this.message = "Cannot find the middleware module"
      }
    }

    function M(e) {
      return JSON.stringify({
        message: e.message,
        stack: e.stack
      })
    }
  }
]);