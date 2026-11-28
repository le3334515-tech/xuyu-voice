(globalThis.TURBOPACK || (globalThis.TURBOPACK = [])).push(["object" == typeof document ? document.currentScript :
  void 0, 36180, e => {
    "use strict";
    var s = e.i(43476),
      n = e.i(72520),
      r = e.i(15057),
      a = e.i(71930),
      d = e.i(43531),
      i = e.i(86536),
      t = e.i(95242),
      o = e.i(75254);
    let c = (0, o.f)("shield-check", [
        ["path", {
          d: "M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z",
          key: "oel41y"
        }],
        ["path", {
          d: "m9 12 2 2 4-4",
          key: "dzmm74"
        }]
      ]),
      l = (0, o.f)("sparkles", [
        ["path", {
          d: "M11.017 2.814a1 1 0 0 1 1.966 0l1.051 5.558a2 2 0 0 0 1.594 1.594l5.558 1.051a1 1 0 0 1 0 1.966l-5.558 1.051a2 2 0 0 0-1.594 1.594l-1.051 5.558a1 1 0 0 1-1.966 0l-1.051-5.558a2 2 0 0 0-1.594-1.594l-5.558-1.051a1 1 0 0 1 0-1.966l5.558-1.051a2 2 0 0 0 1.594-1.594z",
          key: "1s2grr"
        }],
        ["path", {
          d: "M20 2v4",
          key: "1rf3ol"
        }],
        ["path", {
          d: "M22 4h-4",
          key: "gwowj6"
        }],
        ["circle", {
          cx: "4",
          cy: "20",
          r: "2",
          key: "6kqj1y"
        }]
      ]);
    var h = e.i(82373),
      m = e.i(48863),
      f = e.i(71645),
      u = e.i(31343),
      x = e.i(67240),
      p = e.i(52044),
      j = e.i(38482),
      w = e.i(83343);
    let v = "我需要一点时间，但这句话我想用自己的话说。";
    var y = e.i(5545),
      g = e.i(23153),
      N = e.i(42849),
      b = e.i(54283),
      k = e.i(55527),
      z = e.i(95672);

    function I() {
      let e = (0, w.useCopy)(),
        {
          lang: r
        } = (0, w.useLang)(),
        [a, d] = (0, f.useState)(0),
        [i, t] = (0, f.useState)("orbit"),
        [o, c] = (0, f.useState)("ready"),
        [l, m] = (0, f.useState)(0),
        I = "connecting" === o || "speaking" === o,
        [S, _] = (0, f.useState)(0),
        [C, M] = (0, f.useState)(e.demo.noticeIdle),
        R = (0, f.useRef)(null),
        L = (0, f.useRef)(null),
        A = (0, f.useRef)(0),
        B = "en" === r;
      B ? 2 === a ? z.default : N.default : 2 === a ? g.default : y.default;
      let H = B ? 2 === a ? z.default.text : N.default.text : 2 === a ? "我自己来回答。给我一点时间，我会告诉你我需要什么。" : v;
      (0, f.useEffect)(() => {
        M(e.demo.noticeIdle), c("ready"), _(0), d(0)
      }, [e.demo.noticeIdle, r]);
      let T = (0, f.useCallback)(() => {
        A.current++, R.current && (R.current.pause(), R.current.onended = null, R.current.ontimeupdate = null, R
          .current.onerror = null, R.current.onplaying = null)
      }, []);
      (0, f.useEffect)(() => {
        let s = R.current,
          n = () => {
            s && !s.paused && (T(), c("stopped"), M(e.demo.noticePaused))
          },
          r = e => {
            "Escape" === e.key && n()
          },
          a = () => {
            document.hidden && n()
          },
          d = new IntersectionObserver(e => {
            e[0].isIntersecting || n()
          });
        return L.current && d.observe(L.current), window.addEventListener("keydown", r), document
          .addEventListener("visibilitychange", a), () => {
            d.disconnect(), window.removeEventListener("keydown", r), document.removeEventListener(
              "visibilitychange", a), T()
          }
      }, [T, e.demo.noticePaused]);
      let E = (s = a) => {
          T();
          let n = R.current;
          if (!n) return;
          let r = A.current;
          d(s), _(0), c("connecting"), m(e => e + 1), M(1 === s ? e.demo.noticeStopChapter : 2 === s ? e.demo
            .noticeReviseChapter : e.demo.noticeSpeak);
          let i = B ? 2 === s ? z.default : N.default : 2 === s ? g.default : y.default,
            t = i.frames.find(e => "WordBoundaries" === e.type)?.words ?? [],
            o = (0, b.L)(i.text),
            l = [];
          {
            let e = 0;
            for (let s of t) {
              let n = i.text.indexOf(s.word, e),
                r = n >= 0 ? n : e;
              l.push(r), e = r + s.word.length
            }
          }
          n.src = (0, k.f)(B ? `/demo/${2===s?"revised-en":"original-en"}.mp3` :
            `/demo/${2===s?"revised":"original"}.mp3`), n.currentTime = 0;
          let h = 1 === s ? t[5]?.end ?? 1500 : 1 / 0;
          n.ontimeupdate = () => {
            A.current === r && (() => {
              let s = 1e3 * n.currentTime,
                r = 0;
              for (let e = 0; e < t.length; e += 1)
                if (t[e].start <= Math.min(s, h)) r = e + 1;
                else break;
              if (s >= h) {
                T(), c("stopped"), M(e.demo.noticeStopped), _((0, b.k)(o, l[Math.min(r, l.length) - 1] ?? 0) +
                  1);
                return
              }
              if (!r) return _(0);
              let a = l[Math.min(r, l.length) - 1] ?? 0;
              _((0, b.k)(o, a) + 1)
            })()
          }, n.onplaying = () => {
            A.current === r && c("speaking")
          }, n.onended = () => {
            A.current === r && (T(), _(o.length), c("complete"), M(e.demo.noticeFinished))
          }, n.onerror = () => {
            A.current === r && (T(), c("error"), M(e.demo.noticeLoadFail))
          }, n.play().catch(() => {
            A.current === r && (T(), c("error"), M(e.demo.noticeStartFail))
          })
        },
        P = () => {
          I && (T(), c("stopped"), M(e.demo.noticeStoppedByYou))
        },
        F = [e.demo.chapterSpeak, e.demo.chapterInterrupt, e.demo.chapterRevise];
      return (0, s.jsxs)("div", {
        className: "demo-card choreography-demo",
        ref: L,
        children: [(0, s.jsxs)("div", {
          className: "demo-top",
          children: [(0, s.jsxs)("span", {
            children: [(0, s.jsx)(h.f, {
              size: 18
            }), " ", e.demo.topLeft]
          }), (0, s.jsxs)("span", {
            children: [(0, s.jsx)("i", {
              className: "status-dot"
            }), " ", e.demo.topRight]
          })]
        }), (0, s.jsxs)("div", {
          className: "choreography-toolbar",
          children: [(0, s.jsxs)("div", {
            children: [(0, s.jsx)("span", {
              className: "choreography-kicker",
              children: e.demo.eyebrow
            }), (0, s.jsx)("h2", {
              children: e.demo.titles[a]
            })]
          }), (0, s.jsx)("div", {
            className: "chapter-switch",
            "aria-label": e.demo.chaptersLabel,
            children: F.map((e, r) => (0, s.jsxs)("button", {
              onClick: () => r === a && I ? P() : E(r),
              "aria-pressed": a === r,
              children: [(0, s.jsxs)("span", {
                children: ["0", r + 1]
              }), e, (0, s.jsx)(n.f, {
                size: 15
              })]
            }, e))
          })]
        }), (0, s.jsx)("div", {
          className: "choreography-stage",
          children: (0, s.jsx)(j.f, {
            text: H,
            previousText: 2 === a ? B ? N.default.text : v : "",
            heard: S,
            phase: o,
            run: l,
            sculpture: i
          })
        }), (0, s.jsxs)("div", {
          className: "choreography-actions",
          children: [(0, s.jsxs)("button", {
            className: "button primary",
            onClick: I ? P : () => E(),
            children: [I ? (0, s.jsx)(p.f, {
              size: 16,
              fill: "currentColor"
            }) : S ? (0, s.jsx)(x.f, {
              size: 18
            }) : (0, s.jsx)(u.f, {
              size: 17,
              fill: "currentColor"
            }), I ? e.demo.stop : S ? e.demo.playAgain : e.demo.play]
          }), (0, s.jsx)("p", {
            role: "status",
            children: C
          }), (0, s.jsxs)("div", {
            className: "sculpture-picker",
            role: "group",
            "aria-label": e.demo.motionLabel,
            children: [(0, s.jsx)("span", {
              children: e.demo.motion
            }), [
              ["orbit", e.demo.motionOrbit],
              ["ribbon", e.demo.motionRibbon],
              ["bloom", e.demo.motionBloom],
              ["calm", e.demo.motionCalm]
            ].map(([e, n]) => (0, s.jsx)("button", {
              "aria-pressed": i === e,
              onClick: () => t(e),
              children: n
            }, e))]
          })]
        }), (0, s.jsx)("audio", {
          ref: R,
          preload: "none"
        })]
      })
    }

    function S({
      children: e,
      className: n = ""
    }) {
      let r = (0, f.useRef)(null),
        [a, d] = (0, f.useState)(!1);
      return (0, f.useEffect)(() => {
        if (!r.current || window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
        let e = new IntersectionObserver(s => {
          s[0].isIntersecting && (d(!0), e.disconnect())
        }, {
          threshold: .12
        });
        return e.observe(r.current), () => e.disconnect()
      }, []), (0, s.jsx)("div", {
        ref: r,
        className: `reveal ${n}`,
        "data-entered": a,
        children: e
      })
    }
    var _ = e.i(58105),
      C = e.i(71997),
      M = e.i(93539);
    let R = "/speak/index.html";
    e.s(["HomeContent", 0, function() {
      let {
        copy: e,
        lang: o
      } = (0, w.useLang)();
      return (0, s.jsxs)("main", {
        className: "landing",
        children: [(0, s.jsx)(_.f, {
          zh: "续语传心 — 为你说不出口的那句话",
          en: "Xuyu — A voice for what you mean"
        }), (0, s.jsx)("a", {
          href: "#experience",
          className: "skip-link",
          children: e.nav.skipToExperience
        }), (0, s.jsxs)("header", {
          className: "site-nav",
          children: [(0, s.jsx)(m.f, {}), (0, s.jsxs)("nav", {
            "aria-label": e.nav.mainNav,
            children: [(0, s.jsx)("a", {
              href: "#experience",
              children: e.nav.experience
            }), (0, s.jsx)("a", {
              href: "#how-it-works",
              children: e.nav.madeForYou
            })]
          }), (0, s.jsxs)("div", {
            className: "site-nav-actions",
            children: [(0, s.jsx)(M.f, {
              className: "icon-button theme-toggle"
            }), (0, s.jsx)(w.LangToggle, {
              className: "icon-button lang-button"
            }), (0, s.jsxs)("a", {
              className: "button primary",
              href: R,
              children: [e.nav.startSpeaking, " ", (0, s.jsx)(r.f, {
                size: 17
              })]
            })]
          })]
        }), (0, s.jsxs)("section", {
          className: "hero",
          children: [(0, s.jsxs)("div", {
            className: "hero-copy",
            children: [(0, s.jsxs)("div", {
              className: "award-note",
              children: [(0, s.jsx)(l, {
                size: 15
              }), " ", e.home.award]
            }), (0, s.jsxs)("h1", {
              children: [e.home.heroLine1, (0, s.jsx)("br", {}), (0, s.jsx)("span", {
                children: e.home.heroLine2
              })]
            })]
          }), (0, s.jsxs)("div", {
            className: "hero-aside",
            children: [(0, s.jsxs)("p", {
              children: [e.home.heroP1, (0, s.jsx)("br", {}), e.home.heroP2]
            }), (0, s.jsxs)("a", {
              className: "button primary hero-cta",
              href: R,
              children: [e.home.heroCta, " ", (0, s.jsx)(n.f, {
                size: 20
              })]
            }), (0, s.jsxs)("span", {
              className: "hero-footnote",
              children: [(0, s.jsx)(d.f, {
                size: 14
              }), " ", e.home.heroFootnote]
            }), (0, s.jsx)(C.f, {})]
          })]
        }), (0, s.jsx)("section", {
          className: "experience-stage",
          id: "experience",
          "aria-label": e.demo.chaptersLabel,
          children: (0, s.jsx)(I, {})
        }), (0, s.jsxs)("div", {
          className: "principle-strip",
          children: [(0, s.jsxs)("p", {
            children: [e.home.principle, " ", (0, s.jsx)("strong", {
              children: e.home.principleStrong
            })]
          }), (0, s.jsxs)("span", {
            children: [(0, s.jsx)(h.f, {
              size: 18
            }), " ", e.home.poweredBy]
          }), (0, s.jsxs)("span", {
            children: [e.home.adaptedFrom, " ", (0, s.jsx)(r.f, {
              size: 15
            })]
          })]
        }), (0, s.jsx)(S, {
          className: "editorial-section",
          children: (0, s.jsxs)("section", {
            id: "how-it-works",
            children: [(0, s.jsxs)("div", {
              className: "section-heading",
              children: [(0, s.jsx)("span", {
                className: "eyebrow",
                children: e.home.editorialEyebrow
              }), (0, s.jsxs)("h2", {
                children: [e.home.editorialH2a, (0, s.jsx)("br", {}), (0, s.jsx)(
                  "span", {
                    children: e.home.editorialH2b
                  })]
              }), (0, s.jsx)("p", {
                children: e.home.editorialP
              })]
            }), (0, s.jsxs)("div", {
              className: "feature-grid",
              children: [(0, s.jsxs)("article", {
                className: "feature-card compose-feature",
                children: [(0, s.jsxs)("div", {
                  className: "feature-top",
                  children: [(0, s.jsx)("span", {
                    className: "feature-icon",
                    children: (0, s.jsx)(h.f, {
                      size: 23
                    })
                  }), (0, s.jsx)("span", {
                    children: e.home.f1Index
                  })]
                }), (0, s.jsxs)("h3", {
                  children: [e.home.f1H3a, (0, s.jsx)("br", {}), e.home.f1H3b]
                }), (0, s.jsx)("p", {
                  children: e.home.f1P
                }), (0, s.jsxs)("div", {
                  className: "mini-composer",
                  "aria-hidden": "true",
                  children: [(0, s.jsxs)("span", {
                    children: [e.home.f1Sample, (0, s.jsx)("span", {
                      className: "static-caret"
                    }), "en" === o ? "." : "。"]
                  }), (0, s.jsxs)("div", {
                    children: [(0, s.jsx)("span", {
                      children: e.home.f1Caption
                    }), (0, s.jsx)(h.f, {
                      size: 17
                    })]
                  })]
                })]
              }), (0, s.jsxs)("article", {
                className: "feature-card pause-feature",
                children: [(0, s.jsxs)("div", {
                  className: "feature-top",
                  children: [(0, s.jsx)("span", {
                    className: "feature-icon",
                    children: (0, s.jsx)(t.f, {
                      size: 23
                    })
                  }), (0, s.jsx)("span", {
                    children: e.home.f2Index
                  })]
                }), (0, s.jsxs)("h3", {
                  children: [e.home.f2H3a, (0, s.jsx)("br", {}), e.home.f2H3b]
                }), (0, s.jsx)("p", {
                  children: e.home.f2P
                }), (0, s.jsxs)("div", {
                  className: "mini-revision",
                  "aria-hidden": "true",
                  children: [(0, s.jsx)("span", {
                    className: "revision-old",
                    children: e.home.f2Old
                  }), (0, s.jsx)(n.f, {
                    size: 16
                  }), (0, s.jsx)("strong", {
                    children: e.home.f2New
                  })]
                })]
              }), (0, s.jsxs)("article", {
                className: "feature-card show-feature",
                children: [(0, s.jsxs)("div", {
                  className: "feature-top",
                  children: [(0, s.jsx)("span", {
                    className: "feature-icon",
                    children: (0, s.jsx)(i.f, {
                      size: 23
                    })
                  }), (0, s.jsx)("span", {
                    children: e.home.f3Index
                  })]
                }), (0, s.jsxs)("h3", {
                  children: [e.home.f3H3a, (0, s.jsx)("br", {}), e.home.f3H3b]
                }), (0, s.jsx)("p", {
                  children: e.home.f3P
                }), (0, s.jsxs)("div", {
                  className: "mini-listener",
                  "aria-hidden": "true",
                  children: [(0, s.jsx)("span", {
                    children: e.home.f3Tag
                  }), (0, s.jsxs)("strong", {
                    children: [e.home.f3StrongA, (0, s.jsx)("br", {}), e
                      .home.f3StrongB
                    ]
                  }), (0, s.jsx)("span", {
                    children: e.brand.name
                  })]
                })]
              })]
            })]
          })
        }), (0, s.jsxs)(S, {
          className: "everyday-section",
          children: [(0, s.jsxs)("div", {
            className: "everyday-copy",
            children: [(0, s.jsx)("span", {
              className: "eyebrow",
              children: e.home.everydayEyebrow
            }), (0, s.jsxs)("h2", {
              children: [e.home.everydayH2a, (0, s.jsx)("br", {}), (0, s.jsx)("span", {
                children: e.home.everydayH2b
              })]
            }), (0, s.jsx)("p", {
              children: e.home.everydayP
            }), (0, s.jsxs)("a", {
              className: "quiet-link",
              href: R,
              children: [e.home.everydayLink, " ", (0, s.jsx)(n.f, {
                size: 18
              })]
            }), (0, s.jsxs)("div", {
              className: "everyday-checks",
              children: [(0, s.jsxs)("span", {
                children: [(0, s.jsx)(d.f, {
                  size: 16
                }), " ", e.home.check1]
              }), (0, s.jsxs)("span", {
                children: [(0, s.jsx)(d.f, {
                  size: 16
                }), " ", e.home.check2]
              }), (0, s.jsxs)("span", {
                children: [(0, s.jsx)(d.f, {
                  size: 16
                }), " ", e.home.check3]
              })]
            })]
          }), (0, s.jsxs)("div", {
            className: "phrase-preview",
            children: [(0, s.jsxs)("div", {
              className: "phrase-preview-heading",
              children: [(0, s.jsx)("span", {
                className: "feature-icon",
                children: (0, s.jsx)(a.f, {
                  size: 21
                })
              }), (0, s.jsxs)("div", {
                children: [(0, s.jsx)("strong", {
                  children: e.home.libraryTitle
                }), (0, s.jsx)("span", {
                  children: e.home.librarySub
                })]
              })]
            }), (0, s.jsxs)("a", {
              href: `${R}?starter=more-time`,
              children: [(0, s.jsx)("span", {
                className: "phrase-letter lavender",
                children: "Aa"
              }), (0, s.jsx)("span", {
                children: e.starters[0]
              }), (0, s.jsx)(r.f, {
                size: 20
              })]
            }), (0, s.jsxs)("a", {
              href: `${R}?starter=ask-me`,
              children: [(0, s.jsx)("span", {
                className: "phrase-letter peach",
                children: "Aa"
              }), (0, s.jsx)("span", {
                children: e.starters[1]
              }), (0, s.jsx)(r.f, {
                size: 20
              })]
            }), (0, s.jsxs)("a", {
              href: `${R}?starter=try-again`,
              children: [(0, s.jsx)("span", {
                className: "phrase-letter green",
                children: "Aa"
              }), (0, s.jsx)("span", {
                children: e.starters[2]
              }), (0, s.jsx)(r.f, {
                size: 20
              })]
            }), (0, s.jsxs)("p", {
              children: [(0, s.jsx)(c, {
                size: 15
              }), " ", e.home.librarySavedNote]
            })]
          })]
        }), (0, s.jsxs)(S, {
          className: "trust-section",
          children: [(0, s.jsxs)("div", {
            className: "trust-heading",
            children: [(0, s.jsx)(c, {
              size: 28
            }), (0, s.jsxs)("h2", {
              children: [e.home.trustH2a, (0, s.jsx)("br", {}), (0, s.jsx)("span", {
                children: e.home.trustH2b
              })]
            })]
          }), (0, s.jsxs)("div", {
            children: [(0, s.jsx)("p", {
              children: e.home.trustP
            }), (0, s.jsx)("p", {
              className: "small-print",
              children: e.home.trustSmall
            })]
          })]
        }), (0, s.jsxs)("section", {
          className: "closing-section",
          children: [(0, s.jsx)("span", {
            className: "eyebrow",
            children: e.home.closingEyebrow
          }), (0, s.jsxs)("h2", {
            children: [e.home.closingH2a, (0, s.jsx)("br", {}), (0, s.jsx)("span", {
              children: e.home.closingH2b
            })]
          }), (0, s.jsxs)("a", {
            className: "button primary",
            href: R,
            children: [e.home.closingCta, " ", (0, s.jsx)(n.f, {
              size: 20
            })]
          }), (0, s.jsx)("div", {
            className: "closing-wave",
            "aria-hidden": "true",
            children: Array.from({
              length: 19
            }, (e, n) => (0, s.jsx)("i", {
              style: {
                height: `${Math.round(25+Math.sin(n/2)**2*95)}px`
              }
            }, n))
          })]
        }), (0, s.jsxs)("footer", {
          className: "site-footer",
          children: [(0, s.jsx)(m.f, {}), (0, s.jsxs)("span", {
            children: [e.home.adaptedFrom, " · ", e.home.footerNote]
          })]
        })]
      })
    }], 36180)
  },
  42849, (e, s, n) => {
    s.exports = {
      text: "I need a little more time, but I want to answer this in my own words.",
      language: "english",
      voice: "en-US-AvaMultilingualNeural",
      sampleRate: 24e3,
      firstAudioMs: 0,
      audioBytes: 22176,
      durationMs: 3338,
      wordTimingReceived: !0,
      frames: [{
        type: "FlushDone",
        flush_id: 0,
        audio_duration_ms: 3338
      }, {
        type: "WordBoundaries",
        flush_id: 0,
        audio_start_ms: 0,
        words: [{
          word: "I",
          start: 100,
          end: 200,
          confidence: 1
        }, {
          word: "need",
          start: 200,
          end: 425,
          confidence: 1
        }, {
          word: "a",
          start: 438,
          end: 475,
          confidence: 1
        }, {
          word: "little",
          start: 488,
          end: 712,
          confidence: 1
        }, {
          word: "more",
          start: 712,
          end: 875,
          confidence: 1
        }, {
          word: "time",
          start: 888,
          end: 1300,
          confidence: 1
        }, {
          word: "but",
          start: 1325,
          end: 1550,
          confidence: 1
        }, {
          word: "I",
          start: 1562,
          end: 1638,
          confidence: 1
        }, {
          word: "want",
          start: 1650,
          end: 1812,
          confidence: 1
        }, {
          word: "to",
          start: 1825,
          end: 1875,
          confidence: 1
        }, {
          word: "answer",
          start: 1888,
          end: 2200,
          confidence: 1
        }, {
          word: "this",
          start: 2212,
          end: 2388,
          confidence: 1
        }, {
          word: "in",
          start: 2400,
          end: 2462,
          confidence: 1
        }, {
          word: "my",
          start: 2475,
          end: 2650,
          confidence: 1
        }, {
          word: "own",
          start: 2662,
          end: 2825,
          confidence: 1
        }, {
          word: "words",
          start: 2838,
          end: 3338,
          confidence: 1
        }]
      }],
      words: ["I", "need", "a", "little", "more", "time", "but", "I", "want", "to", "answer", "this", "in", "my",
        "own", "words"
      ]
    }
  },
  5545, (e, s, n) => {
    s.exports = {
      text: "我需要一点时间，但这句话我想用自己的话说。",
      language: "chinese",
      voice: "zh-CN-XiaoxiaoNeural",
      sampleRate: 24e3,
      firstAudioMs: 0,
      audioBytes: 27216,
      durationMs: 3975,
      wordTimingReceived: !0,
      frames: [{
        type: "FlushDone",
        flush_id: 0,
        audio_duration_ms: 3975
      }, {
        type: "WordBoundaries",
        flush_id: 0,
        audio_start_ms: 0,
        words: [{
          word: "我",
          start: 100,
          end: 250,
          confidence: 1
        }, {
          word: "需要",
          start: 250,
          end: 512,
          confidence: 1
        }, {
          word: "一点",
          start: 525,
          end: 788,
          confidence: 1
        }, {
          word: "时间",
          start: 800,
          end: 1325,
          confidence: 1
        }, {
          word: "但",
          start: 1662,
          end: 1825,
          confidence: 1
        }, {
          word: "这",
          start: 1838,
          end: 1988,
          confidence: 1
        }, {
          word: "句",
          start: 1988,
          end: 2112,
          confidence: 1
        }, {
          word: "话",
          start: 2112,
          end: 2450,
          confidence: 1
        }, {
          word: "我",
          start: 2550,
          end: 2675,
          confidence: 1
        }, {
          word: "想",
          start: 2675,
          end: 2850,
          confidence: 1
        }, {
          word: "用",
          start: 2862,
          end: 3012,
          confidence: 1
        }, {
          word: "自己",
          start: 3038,
          end: 3325,
          confidence: 1
        }, {
          word: "的",
          start: 3325,
          end: 3438,
          confidence: 1
        }, {
          word: "话",
          start: 3438,
          end: 3650,
          confidence: 1
        }, {
          word: "说",
          start: 3650,
          end: 3975,
          confidence: 1
        }]
      }]
    }
  },
  95672, (e, s, n) => {
    s.exports = {
      text: "I want to answer for myself. Give me a moment, and I will tell you what I need.",
      language: "english",
      voice: "en-US-AvaMultilingualNeural",
      sampleRate: 24e3,
      firstAudioMs: 0,
      audioBytes: 27504,
      durationMs: 4200,
      wordTimingReceived: !0,
      frames: [{
        type: "FlushDone",
        flush_id: 0,
        audio_duration_ms: 4200
      }, {
        type: "WordBoundaries",
        flush_id: 0,
        audio_start_ms: 0,
        words: [{
          word: "I",
          start: 100,
          end: 175,
          confidence: 1
        }, {
          word: "want",
          start: 188,
          end: 350,
          confidence: 1
        }, {
          word: "to",
          start: 362,
          end: 412,
          confidence: 1
        }, {
          word: "answer",
          start: 425,
          end: 775,
          confidence: 1
        }, {
          word: "for",
          start: 775,
          end: 888,
          confidence: 1
        }, {
          word: "myself",
          start: 888,
          end: 1550,
          confidence: 1
        }, {
          word: "Give",
          start: 1938,
          end: 2062,
          confidence: 1
        }, {
          word: "me",
          start: 2075,
          end: 2200,
          confidence: 1
        }, {
          word: "a",
          start: 2212,
          end: 2250,
          confidence: 1
        }, {
          word: "moment",
          start: 2262,
          end: 2738,
          confidence: 1
        }, {
          word: "and",
          start: 2750,
          end: 2938,
          confidence: 1
        }, {
          word: "I",
          start: 3038,
          end: 3112,
          confidence: 1
        }, {
          word: "will",
          start: 3112,
          end: 3212,
          confidence: 1
        }, {
          word: "tell",
          start: 3225,
          end: 3425,
          confidence: 1
        }, {
          word: "you",
          start: 3438,
          end: 3525,
          confidence: 1
        }, {
          word: "what",
          start: 3525,
          end: 3650,
          confidence: 1
        }, {
          word: "I",
          start: 3662,
          end: 3738,
          confidence: 1
        }, {
          word: "need",
          start: 3738,
          end: 4200,
          confidence: 1
        }]
      }],
      words: ["I", "want", "to", "answer", "for", "myself", "Give", "me", "a", "moment", "and", "I", "will",
        "tell", "you", "what", "I", "need"
      ]
    }
  },
  23153, (e, s, n) => {
    s.exports = {
      text: "我自己来回答。给我一点时间，我会告诉你我需要什么。",
      language: "chinese",
      voice: "zh-CN-XiaoxiaoNeural",
      sampleRate: 24e3,
      firstAudioMs: 0,
      audioBytes: 33120,
      durationMs: 4925,
      wordTimingReceived: !0,
      frames: [{
        type: "FlushDone",
        flush_id: 0,
        audio_duration_ms: 4925
      }, {
        type: "WordBoundaries",
        flush_id: 0,
        audio_start_ms: 0,
        words: [{
          word: "我",
          start: 100,
          end: 238,
          confidence: 1
        }, {
          word: "自己",
          start: 250,
          end: 612,
          confidence: 1
        }, {
          word: "来",
          start: 612,
          end: 775,
          confidence: 1
        }, {
          word: "回答",
          start: 788,
          end: 1288,
          confidence: 1
        }, {
          word: "给",
          start: 1862,
          end: 2012,
          confidence: 1
        }, {
          word: "我",
          start: 2012,
          end: 2100,
          confidence: 1
        }, {
          word: "一点",
          start: 2112,
          end: 2400,
          confidence: 1
        }, {
          word: "时间",
          start: 2412,
          end: 2900,
          confidence: 1
        }, {
          word: "我",
          start: 3162,
          end: 3275,
          confidence: 1
        }, {
          word: "会",
          start: 3275,
          end: 3400,
          confidence: 1
        }, {
          word: "告诉",
          start: 3412,
          end: 3725,
          confidence: 1
        }, {
          word: "你",
          start: 3725,
          end: 3850,
          confidence: 1
        }, {
          word: "我",
          start: 3850,
          end: 4150,
          confidence: 1
        }, {
          word: "需要",
          start: 4238,
          end: 4538,
          confidence: 1
        }, {
          word: "什么",
          start: 4550,
          end: 4925,
          confidence: 1
        }]
      }]
    }
  }
]);