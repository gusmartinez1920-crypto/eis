import pandas as pd
import numpy as np
import sys
import os

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from validation.kramers_kronig import KramersKronigValidator
from models.circuit_models import CircuitFitter
from analysis.corrosion_analysis import CorrosionAnalyzer, MATERIALS
from visualization.plots import EISPlotter

def run_eis_analysis(data_file, material='Mg', save_plots=True):
    """
    Complete EIS analysis pipeline
    
    Args:
        data_file: Path to CSV with columns: Frequency_Hz, Z_real_ohm, Z_imag_ohm
        material: Material type for corrosion analysis ('Mg', 'Zn', 'Al', 'Fe')
        save_plots: Whether to save generated plots
    """
    print("=" * 60)
    print("  ANTIGRAVITY-EIS: Electrochemical Impedance Spectroscopy Analysis")
    print("=" * 60)
    
    # 1. Load Data
    print("\n[1/6] Loading EIS data...")
    try:
        data = pd.read_csv(data_file)
        freq = data['Frequency_Hz'].values
        z_real = data['Z_real_ohm'].values
        z_imag = data['Z_imag_ohm'].values
        print(f"   ✓ Loaded {len(freq)} frequency points")
        print(f"   ✓ Frequency range: {freq.min():.2e} - {freq.max():.2e} Hz")
    except Exception as e:
        print(f"   ✗ Error loading data: {e}")
        return
    
    # 2. Kramers-Kronig Validation (Advanced Lin-KK)
    print("\n[2/6] Performing Lin-KK validation (Consistency Check)...")
    validator = KramersKronigValidator(freq, z_real, z_imag)
    kk_result = validator.validate(tolerance=0.08) # Stricter tolerance for Lin-KK
    
    if kk_result['is_valid']:
        print(f"   ✓ {kk_result['message']}")
    else:
        print(f"   ⚠ {kk_result['message']}")
    print(f"   ✓ Residual Error: {kk_result['avg_error']*100:.2f}%")
    
    # 3. Hybrid Circuit Fitting (Akaike Model Selection)
    print("\n[3/6] Fitting and Selecting Optimal Circuit (AIC)...")
    fitter = MultiModelFitter(freq, z_real, z_imag)
    selection = fitter.select_best_model()
    fit_result = selection['data']
    
    print(f"   ✓ Selected Model: {selection['model']}")
    if selection['model'] == "Randles":
        Rs, Rct, Q, n = fit_result['Rs'], fit_result['Rct'], fit_result['Q'], fit_result['n']
        print(f"   ✓ Rs: {Rs:.2f} Ω | Rct: {Rct:.2f} Ω")
    else:
        # Dual Randles params: Rs, Rpo, Cc, Rct, Qdl, n_dl
        p = fit_result['params']
        Rs, Rpo, Cc, Rct, Qdl, n_dl = p
        print(f"   ✓ Rs: {Rs:.2f} Ω | Rpo: {Rpo:.2f} Ω | Rct: {Rct:.2f} Ω")

    # 4. Corrosion Analysis
    print(f"\n[4/6] Performing corrosion analysis ({material})...")
    analyzer = CorrosionAnalyzer(Rct=Rct if selection['model']=="Randles" else Rct, 
                                Rs=Rs, area_cm2=1.0)
    
    mat_props = MATERIALS.get(material)
    if mat_props:
        i_corr = analyzer.calculate_icorr(mat_props['ba'], mat_props['bc'])
        cr_mm = analyzer.calculate_corrosion_rate(i_corr, mat_props['eq_weight'], 
                                                   mat_props['density'])
        
        print(f"   ✓ Polarization Resistance (Rp): {analyzer.Rp:.2f} Ω·cm²")
        print(f"   ✓ i_corr: {i_corr*1e6:.3f} µA/cm² | CR: {cr_mm:.6f} mm/year")
        
        if selection['model'] == "Dual Randles":
            coating = analyzer.analyze_coating(Rpo, Cc)
            print(f"\n   Coating Diagnosis:")
            print(f"   ✓ {coating['coating_status']}")
            print(f"   ✓ Efficiency: {coating['protective_efficiency_percent']:.1f}%")
            if coating['physical_sanity'] != ["Parâmetros consistentes"]:
                for warn in coating['physical_sanity']:
                    print(f"   ⚠ AVISO FÍSICO: {warn}")
    else:
        print(f"   ⚠ Material '{material}' not in database")
    
    # 5. Visualization
    print("\n[5/6] Generating diagnostic plots...")
    plotter = EISPlotter(freq, z_real, z_imag)
    
    if save_plots:
        z_fit = fit_result['z_fitted']
        plotter.plot_nyquist(np.real(z_fit), np.imag(z_fit), 
                            save_path='data/processed/nyquist_plot.png')
        plotter.plot_bode(z_fit, save_path='data/processed/bode_plot.png')
        print("   ✓ Nyquist plot: data/processed/nyquist_plot.png")
        print("   ✓ Bode plot: data/processed/bode_plot.png")
    
    # 6. Export Results
    print("\n[6/6] Exporting results for Origin...")
    plotter.export_for_origin('data/processed/eis_results_origin.csv', fit_result['z_fitted'])
    print("   ✓ CSV exported: data/processed/eis_results_origin.csv")
    
    # Summary Report
    print("\n" + "=" * 60)
    print("  ANALYSIS COMPLETE")
    print("=" * 60)
    print(f"\n  Material: {material}")
    print(f"  Data Quality: {'✓ Valid' if kk_result['is_valid'] else '⚠ Warning'}")
    print(f"  Corrosion Rate: {cr_mm:.6f} mm/year" if mat_props else "  N/A")
    print(f"  Coating: {coating['coating_status']}" if mat_props else "  N/A")
    print("\n" + "=" * 60)

if __name__ == "__main__":
    # Run analysis on sample data
    run_eis_analysis('data/raw/sample_data.csv', material='Mg', save_plots=True)
