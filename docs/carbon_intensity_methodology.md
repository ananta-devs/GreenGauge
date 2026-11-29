# Carbon Intensity Methodology

## 1. Mathematical Formulation
Greenhouse gas emissions equivalent to electrical energy consumption are calculated as:
$$\text{Emissions (gCO}_2\text{e)} = \text{Energy (kWh)} \times I_{grid} \left(\frac{\text{gCO}_2\text{e}}{\text{kWh}}\right)$$

Where $I_{grid}$ is the regional grid emission factor representing the mass of greenhouse gases emitted per kilowatt-hour of electricity generated.

## 2. Supported Units & Conversions
GreenGauge explicitly normalizes and records units:
- **Energy:** Kilowatt-hours (kWh) and Joules (J), where $1 \text{ kWh} = 3,600,000 \text{ J}$.
- **Carbon Intensity:**
  - Standard representation: $\text{gCO}_2\text{e/kWh}$
  - Equivalent representations: $\text{kgCO}_2\text{e/MWh}$ ($1 \text{ kgCO}_2\text{e/MWh} = 1 \text{ gCO}_2\text{e/kWh}$)
  - Conversion: $\text{kgCO}_2\text{e} = \frac{\text{gCO}_2\text{e}}{1000}$

## 3. Emission Factor Sources & Provenance
To ensure offline capability, reproducible testing, and zero reliance on paid geolocation APIs, GreenGauge maintains a built-in regional intensity dataset:
- **India (National Average):** 708.2 gCO₂e/kWh (Source: CEA CO₂ Baseline Database for the Indian Power Sector, Version 19, 2023).
- **United States (National Average):** 388.0 gCO₂e/kWh (Source: EPA eGRID 2022).
- **European Union (Average):** 230.0 gCO₂e/kWh (Source: European Environment Agency 2023).
- **United Kingdom:** 207.0 gCO₂e/kWh (Source: UK DEFRA 2023).
- **Global Fallback:** 475.0 gCO₂e/kWh (Source: IEA Global Energy & Climate Model).

Each recorded session retains the source name, reporting year, and configured region.
