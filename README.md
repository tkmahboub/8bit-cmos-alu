# High-Performance 8-Bit CMOS ALU

An 8-bit arithmetic logic unit developed for digital-logic and CMOS/VLSI implementation using Verilog, DSCH, and Microwind-oriented design artifacts.

![ALU architecture and shared datapath](architecture.png)

## Project goals

- Support arithmetic and bitwise operations on two 8-bit operands.
- Provide carry, zero, and overflow status flags.
- Reuse shared arithmetic hardware to reduce structural cost.
- Evaluate timing, area, routing, and verification evidence toward a **100 MHz target**.

## Interface

| Signal | Width | Description |
| --- | ---: | --- |
| `A[7:0]`, `B[7:0]` | 16 inputs | Unsigned 8-bit operands |
| `S[2:0]` | 3 inputs | Operation selector |
| `R[7:0]` | 8 outputs | ALU result |
| `Carry`, `Zero`, `Overflow` | 3 outputs | Status flags |

## Operations

| `S2:S0` | Operation |
| --- | --- |
| `000` | Addition |
| `001` | Subtraction |
| `010` | AND |
| `011` | OR |
| `100` | XOR |
| `101` | NOT A |
| `110`, `111` | Reserved / zero result |

## Verification summary

- **524,288 / 524,288** exhaustive Boolean vectors passed.
- **22 / 22** timed logic-model vectors passed at 9.9 ns.
- Compiler evidence reports **520 gates**, **30 pins**, and a **632 × 231 µm** layout footprint.
- Structural CMOS topology and Microwind stimulus files are included.

![Project metrics and objectives](overview.png)

> The 9.9 ns result uses an assumed gate-delay model and is not an extracted electrical measurement. Physical DRC, extracted timing, and power sign-off remain Microwind desktop steps.

## Reproduce the checks

```bash
python verify_alu.py
python timed_logic_test.py
```

`verify_alu.py` requires NumPy. The repository also includes verification vectors, timed traces, Microwind input sequences, design metrics, Verilog, and transistor-level SPICE topology.

## Key files

- `ALU8.v` — corrected Verilog implementation
- `ALU8_Microwind.txt` — Microwind-compatible import source
- `ALU8_cmos.sp` — transistor-level CMOS topology
- `verify_alu.py` — exhaustive functional verification
- `timed_logic_test.py` — gate-delay timing model
- `microwind_stimulus.csv` — simulation stimulus plan
- `VLSI_8Bit_ALU_Updated_Report.pdf` — complete engineering report

## Author

**Turki Mahboub** — Computer Engineering student  
[LinkedIn](https://www.linkedin.com/in/turki-mahboub/)
