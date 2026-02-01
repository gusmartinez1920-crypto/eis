import numpy as np

class CorrosionAnalyzer:
    """
    Performs corrosion analysis using Stern-Geary equation
    and extracts coating performance parameters
    """
    
    # Faraday constant (C/mol)
    F = 96485
    
    def __init__(self, Rct, Rs=None, area_cm2=1.0):
        """
        Args:
            Rct: Charge transfer resistance (Ω)
            Rs: Solution resistance (Ω), optional
            area_cm2: Electrode area (cm²)
        """
        self.Rct = Rct
        self.Rs = Rs
        self.area = area_cm2
        
        # Calculate polarization resistance
        self.Rp = Rct if Rs is None else Rct - Rs
    
    def calculate_icorr(self, ba, bc):
        """
        Calculate corrosion current density using Stern-Geary equation:
        
        i_corr = B / Rp
        
        Where B = (ba * bc) / (2.303 * (ba + bc))
        
        Args:
            ba: Anodic Tafel slope (V/decade)
            bc: Cathodic Tafel slope (V/decade, absolute value)
            
        Returns:
            Corrosion current density (A/cm²)
        """
        # Calculate Stern-Geary constant
        B = (ba * bc) / (2.303 * (ba + bc))
        
        # Calculate corrosion current density
        i_corr = B / (self.Rp * self.area)
        
        return i_corr
    
    def calculate_corrosion_rate(self, i_corr, eq_weight, density, unit='mm_year'):
        """
        Calculate corrosion rate from current density.
        
        Formula: CR = (i_corr * EW * K) / (ρ * F)
        
        Args:
            i_corr: Corrosion current density (A/cm²)
            eq_weight: Equivalent weight of metal (g/mol)
            density: Metal density (g/cm³)
            unit: 'mm_year', 'mpy' (mils per year), or 'g_m2_day'
            
        Returns:
            Corrosion rate in specified unit
        """
        # Conversion factors
        K = {
            'mm_year': 3.27e3,      # mm/year
            'mpy': 1.288e5,          # mils per year
            'g_m2_day': 8.954e6      # g/(m²·day)
        }
        
        if unit not in K:
            raise ValueError(f"Unit must be one of {list(K.keys())}")
        
        CR = (i_corr * eq_weight * K[unit]) / (density * self.F)
        
        return CR
    
    def analyze_coating(self, R_coat, C_coat, epsilon_r=3.0):
        """
        Analyze coating degradation from impedance parameters.
        
        Args:
            R_coat: Coating/pore resistance (Ω·cm²)
            C_coat: Coating capacitance (F/cm²)
            epsilon_r: Relative permittivity of coating
            
        Returns:
            Dictionary with coating analysis results
        """
        # Estimate water uptake from capacitance
        # C = (ε₀ * εᵣ * A) / d, where ε₀ = 8.854e-14 F/cm
        epsilon_0 = 8.854e-14
        
        # Assuming typical coating thickness of 100 μm = 0.01 cm
        d_coating = 0.01
        
        # Water absorption fraction (Brasher-Kingsbury equation)
        epsilon_coating = (C_coat * d_coating) / (epsilon_0 * self.area)
        water_fraction = np.log(epsilon_coating / epsilon_r) / np.log(80 / epsilon_r)
        
        # Coating porosity from resistance
        # Lower resistance = higher porosity/degradation
        porosity_indicator = 1 / R_coat if R_coat > 0 else np.inf
        
        # Protective efficiency
        protective_efficiency = (R_coat / (R_coat + self.Rct)) * 100 if R_coat > 0 else 0
        
        return {
            "water_uptake_percent": water_fraction * 100,
            "porosity_indicator": porosity_indicator,
            "protective_efficiency_percent": protective_efficiency,
            "coating_status": self._classify_coating(water_fraction, R_coat),
            "physical_sanity": self._check_physical_sanity(R_coat, C_coat)
        }
    
    def _check_physical_sanity(self, R, C):
        """Checks if parameters make physical sense for a 1cm2 electrode."""
        warnings = []
        if C > 1e-3: warnings.append("Capacitância excessivamente alta (>1mF/cm²). Possível erro de área ou curto-circuito.")
        if C < 1e-13: warnings.append("Capacitância excessivamente baixa (<0.1pF/cm²). Possível erro de conexão.")
        if R < 1: warnings.append("Resistência muito baixa (<1Ω). Possível queda ôhmica não tratada ou erro de escala.")
        return warnings if warnings else ["Parâmetros consistentes"]
    
    def _classify_coating(self, water_fraction, R_coat):
        """Classify coating condition"""
        if R_coat > 1e8:
            return "Excelente - Barreira intacta"
        elif R_coat > 1e6:
            if water_fraction < 0.1:
                return "Bom - Absorção de água inicial"
            else:
                return "Regular - Absorção de água significativa"
        elif R_coat > 1e4:
            return "Degradado - Formação de poros"
        else:
            return "Crítico - Delaminação ou falha do revestimento"

# Example materials database
MATERIALS = {
    "Mg": {"eq_weight": 12.15, "density": 1.74, "ba": 0.12, "bc": 0.15},
    "Zn": {"eq_weight": 32.69, "density": 7.14, "ba": 0.10, "bc": 0.12},
    "Al": {"eq_weight": 8.99, "density": 2.70, "ba": 0.08, "bc": 0.10},
    "Fe": {"eq_weight": 27.92, "density": 7.87, "ba": 0.06, "bc": 0.12},
    "Cu": {"eq_weight": 31.77, "density": 8.96, "ba": 0.10, "bc": 0.10},
    "Steel_1020": {"eq_weight": 27.92, "density": 7.85, "ba": 0.08, "bc": 0.15}
}

if __name__ == "__main__":
    # Example: Magnesium corrosion analysis
    analyzer = CorrosionAnalyzer(Rct=5000, Rs=10, area_cm2=1.0)
    
    mat = MATERIALS["Mg"]
    i_corr = analyzer.calculate_icorr(mat["ba"], mat["bc"])
    cr_mm = analyzer.calculate_corrosion_rate(i_corr, mat["eq_weight"], mat["density"])
    
    print("=== Corrosion Analysis Test (Mg) ===")
    print(f"Polarization Resistance: {analyzer.Rp:.2f} Ω·cm²")
    print(f"Corrosion Current Density: {i_corr*1e6:.2f} µA/cm²")
    print(f"Corrosion Rate: {cr_mm:.4f} mm/year")
    
    # Coating analysis
    coating_results = analyzer.analyze_coating(R_coat=1e7, C_coat=1e-9)
    print(f"\nCoating Status: {coating_results['coating_status']}")
    print(f"Water Uptake: {coating_results['water_uptake_percent']:.2f}%")
    print(f"Protective Efficiency: {coating_results['protective_efficiency_percent']:.1f}%")
