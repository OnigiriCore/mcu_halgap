<img align="right" src="onigiri-icon.svg" width="104" alt="mcu_halgap">

# MCU HalGap

Which HAL calls need work before you port an STM32 application? Get a local checklist from the source tree, without a compiler, SDK, or board.

![Logger example: GPIO matches the source profile, the watchdog needs adaptation, and SPI needs a real DMA backend.](assets/halgap.svg)

## Try it

Python 3.10+ and the standard library are enough. After cloning, scans run offline.

```sh
git clone https://github.com/nekonoe41/mcu_halgap.git
cd mcu_halgap
python3 halgap.py examples/logger
```

```text
NEEDS_ADAPTATION  |  1 file(s) scanned
AUTO                  HAL_GPIO_TogglePin  x1
NEEDS_ADAPTATION      HAL_IWDG_Refresh  x1
NEEDS_DMA_BACKEND     HAL_SPI_Transmit_DMA  x1
Source rules only. No target build or hardware test.
```

The [synthetic logger](examples/logger/logger.c) has three recognizable names. Only one matches the blocking source profile. The watchdog needs a new timeout and reset policy, and a polling loop cannot replace SPI DMA. **100% name recognition is not 100% portability.**

## Scan your application

```sh
python3 halgap.py /path/to/application --explain
```

Point at the application, not a whole SDK. The scan counts lexical matches for STM32 HAL/LL and selected CMSIS-Driver calls, plus markers such as clock setup or multi-pin GPIO masks. It strips C comments and string literals but does not run a preprocessor: declarations and inactive branches can count, and wrappers can hide calls.

- `AUTO` means a source rule matched, not that a specific target supports the operation.
- `AUTO_WITH_SERVICE` needs an asynchronous service. `BLOCKED` means the current rules have no applicable backend, not that a port is impossible.
- `INSUFFICIENT_EVIDENCE` flags missing or incomplete input, including eligible files larger than 2,000,000 bytes. A blocked result can also have evidence gaps.
- By default, a completed scan exits 0. Add `--strict` for exit 1 unless the overall result is `AUTO`. Invalid arguments or a missing directory exit 2.

## Compare target profiles

```sh
python3 tools/migration_accelerator.py customer-report examples/logger --out out
```

Open `out/customer-readiness.html` locally or read `out/assessment.customer.json`. The [six profiles](migration/rules/target_profiles.json) cover selected PIC18, dsPIC33, and PIC32CM devices. Scores are estimates from the bundled rules. Verify board bindings, timing and behavior separately.

For your own project, choose a fresh output directory **outside** the input tree. Review the generated files and ZIP before sharing: API names, technical metadata, and fingerprints remain. No source upload is required.

## Tests and provenance

```sh
python3 -m unittest discover -s tests -v
```

The scanner, rules, schemas, and reporting guide come unchanged from the [OpenPeripheralCore v0.1.0](https://github.com/nekonoe41/OpenPeripheralCore/tree/143b51028d8bdf93b46e18146463fc3d5cbf16ce) `bundle-customer-tool` distribution by **nekonoe41**. Its [manifest](SHA256SUMS) covers all ten upstream files, including the [Apache-2.0 license](LICENSE) and [notices](NOTICE). The tests verify those hashes and exercise the standalone CLI and customer report. This small distribution omits the upstream development corpus; use the command above instead of the upstream self-test.
