# Glossary

## LCA terms

| Term | Plain-words meaning |
|---|---|
| **LCA (Life Cycle Assessment)** | Adding up the environmental impact of a product over its whole life: raw materials, making, transport, use and disposal. Standardised in ISO 14040/14044. |
| **CO2e (CO2 equivalent)** | All greenhouse gases converted to "the amount of CO2 that would cause the same warming" (usually over 100 years, *GWP100*). Methane ≈ 27–30× CO2. |
| **Emission factor** | A conversion rate from activity to emissions, e.g. 2.86 kg CO2e per kg of steel. |
| **Activity data** | How much of something happened: kg of material, km travelled, kWh used. Emissions = activity × factor. |
| **Functional unit** | *What* exactly you're assessing, defined by the function it delivers, e.g. "1 laptop used for 4 years". Without it, comparisons are meaningless. |
| **System boundary** | Which life-cycle stages and processes are included (and, just as importantly, which are not). |
| **Cradle-to-gate** | From raw-material extraction to the factory gate. Our material factors are cradle-to-gate. |
| **Cradle-to-grave** | The whole life, including use and disposal. |
| **Bill of materials (BoM)** | The list of materials (and masses) a product is made of. |
| **tonne·km (t·km)** | Moving one tonne over one kilometre: the activity unit for freight. |
| **Hotspot** | The stage or item that contributes most to the total: where design changes pay off most. |
| **Primary / secondary data** | Primary: measured for *your* product. Secondary: generic averages from a database (like ours). |
| **Grid carbon intensity** | gCO2 emitted per kWh of electricity, which varies with the energy mix. |
| **DESNZ** | UK Department for Energy Security and Net Zero, which publishes the factors we use. |

## Programming terms

| Term | Plain-words meaning |
|---|---|
| **Pure function** | Same inputs → same output, and no side effects (no printing, files, globals). Easiest code to test. |
| **Side effect** | Anything a function does besides returning a value: printing, writing a file, calling an API. |
| **I/O** | Input/output: talking to files, screen, keyboard, network. |
| **Separation of concerns** | Each part of the code has one job; e.g. file reading and maths live in different modules. |
| **API** | The "contract" for using some code: what to give it, what you get back, which errors it can raise. Also used for web services you call over HTTP. |
| **CLI** | Command-line interface: a program you control by typing arguments in the terminal. |
| **Exit code** | The number a program returns when it ends: 0 = success, anything else = failure. |
| **stdout / stderr** | The two output channels of a program: normal results vs errors and logs. |
| **Exception** | Python's way of signalling an error. It travels up through function calls until something catches it (`try/except`). |
| **Validation** | Checking input is well-formed before using it. |
| **Test / assertion** | Code that runs your code and checks the result (`assert result == expected`). |
| **Fixture** | A reusable piece of test setup that pytest provides to a test (e.g. `tmp_path`, `capsys`). |
| **Fake / mock** | A stand-in object used in tests instead of a real one (e.g. a fake HTTP session). |
| **Dependency injection** | Passing a function's collaborators (session, clock, sleep…) in as arguments, so tests can swap in fakes. |
| **Timeout** | The maximum time to wait for something (like a network response) before giving up. |
| **Exponential backoff** | Waiting longer after each failed retry (1 s, 2 s, 4 s…) to avoid hammering a struggling server. |
| **Graceful degradation** | Keeping working (with reduced quality) when part of the system fails, and saying so. |
| **Virtual environment** | A private, per-project folder of Python packages. |
| **Dataclass** | A Python class whose main job is to hold data; `@dataclass` writes the boilerplate for you. |
| **Requirement / traceability** | A checkable "shall" statement, linked to the test that proves it. |
| **Branch / commit** | Git concepts: a commit is a save point; a branch is a line of save points you can switch between. |
