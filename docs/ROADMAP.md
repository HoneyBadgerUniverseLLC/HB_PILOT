# HB PILOT roadmap

The original 1981 transcription and photographs are immutable historical sources.
Reconstructed behavior and modern extensions must be labelled separately.

- 0.2: modern integer expressions, bounded random numbers, string assignment,
  configurable runtime budget, automated regression and archive tests.
- 0.3: FREDDIE 4.2 separate repair overlay; string storage, comparisons, random generation and separated storage implemented and emulator-tested; independent Python V4.2 mode and differential tests implemented; editor edge cases and physical hardware qualification remain.
- 0.4: Studio breakpoints, variable and call stack inspection, integrated input,
  recovery and accessible editor navigation.
- 0.5: portable conformance suite and Gizmo/OS, Pico/OS ports; hardware tests.
- 0.9: packaging, examples, manuals, platform qualification.
- 1.0: documented stable language and supported runtime targets.

Historical behavior is qualified only by explicit tests; the current Python
legacy mode remains a subset. Hardware timing and expanded RAM requirements
must be verified separately from emulator results.

Studio 0.4: debugger, inspector, integrated terminal, line numbers, find/replace, examples menu, language reference and recovery implemented. Platform-specific GUI qualification remains separate from headless tests.

0.5 native preview: Gizmo 65C02 and Pico ARM builds, shared portable dialect and conformance cases implemented. Physical loaders, broader command coverage and distribution are outstanding.

1.0 scope: stable desktop interpreter and Studio; historical restoration and native ports remain separately qualified previews. Ten tested examples, desktop packaging and a release qualification guide are included. Native filesystem persistence and physical-device tests remain follow-up work.
