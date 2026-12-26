# HB PILOT 1.0.1

<!-- hbu-portfolio-badges -->
[![Qualification](https://github.com/HoneyBadgerUniverseLLC/HB_PILOT/actions/workflows/qualification.yml/badge.svg?branch=main)](https://github.com/HoneyBadgerUniverseLLC/HB_PILOT/actions/workflows/qualification.yml) [![Release](https://img.shields.io/github/v/release/HoneyBadgerUniverseLLC/HB_PILOT?include_prereleases)](https://github.com/HoneyBadgerUniverseLLC/HB_PILOT/releases) [![License](https://img.shields.io/github/license/HoneyBadgerUniverseLLC/HB_PILOT)](https://github.com/HoneyBadgerUniverseLLC/HB_PILOT/blob/main/LICENSE)
<!-- /hbu-portfolio-badges -->

[Project Wiki](https://github.com/HoneyBadgerUniverseLLC/HB_PILOT/wiki)

A small programming language with a long history.

In 1981, at age fifteen, James Temple wrote a PILOT editor and interpreter for his father's KIM-1. Forty-five years later, the handwritten machine-code listings were recovered and made to run again. Honey Badger PILOT is the modern successor that Super PILOT was intended to become.

| Edition | Contents |
|---|---|
| [FREDDIE PILOT — original](freddie/original/) | Recovered 1981 editor V3.0 and interpreter V4.0, with original addresses and bytes |
| [FREDDIE PILOT — amended](freddie/amended/) | Separate corrected 6502 edition, including V4.1 decimal division and V4.2 memory, string and random-number repairs |
| [Honey Badger PILOT](honey_badger/) | Modern Python interpreter and desktop editor |

## The original handwritten source

[Browse the 1981 notebook photographs](freddie/original/photos/README.md): 11 editor pages and 18 interpreter sheets, preserved at their original photographic resolution. The [hexadecimal transcription](freddie/original/pages.txt) was recovered from these pages.

<a href="freddie/original/photos/README.md"><img src="freddie/original/photos/IMG_1602.jpeg" width="360" alt="First page of the handwritten FREDDIE PILOT editor"></a>

## Getting started

From the repository root, run:

```sh
python3 honey_badger/studio.py
```

Python 3 and Tkinter are required for the desktop editor. See the [user's guide](docs/USER_GUIDE.md) for the 6502 editions, command-line use, and the compatibility modes.

## Documentation

- [Historical account](docs/HISTORY.md)
- [User's guide](docs/USER_GUIDE.md)
- [Lessons](docs/LESSONS.md)
- [Language reference](docs/LANGUAGE.md)
- [Compatibility modes](docs/COMPATIBILITY.md)
- [Studio guide](docs/STUDIO.md)
- [Native port preview](ports/README.md)
- [Technical and preservation notes](docs/TECHNICAL.md)
- [Development roadmap](docs/ROADMAP.md)
- [Release scope and qualification](docs/RELEASE.md)

The original transcription is not silently corrected. Later additions are identified separately. The desktop edition is the 1.0 release target. Native ports are optional previews; historical compatibility is tested by command and is not exhaustive.

## License

Maintained by **Honey Badger Universe LLC**. The GPLv3 transition applies from the 1.0 release cycle; the original v1.0.0 MIT distribution remains available under its original terms. See [NOTICE.md](NOTICE.md).

Software, including the recovered 1981 code and new native ports, is [GPLv3 licensed](LICENSE). The original notebook photographs and written documentation are [CC BY 4.0](LICENSE-CC-BY-4.0). See [copyright and attribution](NOTICE.md) for the exact scope. Third-party dependencies retain their own licenses.
