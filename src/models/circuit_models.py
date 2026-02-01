import numpy as np
from scipy.optimize import least_squares

class CircuitElement:
    """Base class for circuit elements"""
    def impedance(self, omega):
        raise NotImplementedError

class Resistor(CircuitElement):
    """Pure resistor: Z = R"""
    def __init__(self, R):
        self.R = R
    
    def impedance(self, omega):
        return np.full_like(omega, self.R, dtype=complex)

class Capacitor(CircuitElement):
    """Pure capacitor: Z = 1/(jωC)"""
    def __init__(self, C):
        self.C = C
    
    def impedance(self, omega):
        return 1 / (1j * omega * self.C)

class CPE(CircuitElement):
    """Constant Phase Element: Z = 1/(Q(jω)^n)"""
    def __init__(self, Q, n):
        self.Q = Q  # CPE coefficient
        self.n = n  # CPE exponent (0=R, 1=C)
    
    def impedance(self, omega):
        return 1 / (self.Q * (1j * omega)**self.n)

class Warburg(CircuitElement):
    """Warburg diffusion element: Z = σ/√ω * (1-j)"""
    def __init__(self, sigma):
        self.sigma = sigma
    
    def impedance(self, omega):
        return self.sigma / np.sqrt(omega) * (1 - 1j)

class DualRandlesCircuit:
    """
    Model for porous/deteriorated coatings:
    Rs + [Rpo || Cc] + [Rct || Cdl]
    
    Rs: Solution Res
    Rpo: Pore resistance
    Cc: Coating capacitance
    Rct: Charge transfer resistance
    Cdl: Double layer capacitance (modeled as CPE)
    """
    def __init__(self, Rs, Rpo, Cc, Rct, Qdl, n_dl):
        self.Rs = Rs
        self.Rpo = Rpo
        self.Cc = Cc
        self.Rct = Rct
        self.Qdl = Qdl
        self.n_dl = n_dl
    
    def impedance(self, omega):
        Z_co = 1 / (1j * omega * self.Cc)
        layer1 = (self.Rpo * Z_co) / (self.Rpo + Z_co)
        
        Z_dl = 1 / (self.Qdl * (1j * omega)**self.n_dl)
        layer2 = (self.Rct * Z_dl) / (self.Rct + Z_dl)
        
        return self.Rs + layer1 + layer2

class RandlesCircuit:
    """
    Randles equivalent circuit model:
    Rs + [Rct || CPE]
    
    Where:
    - Rs: Solution resistance
    - Rct: Charge transfer resistance
    - CPE: Constant phase element (double layer capacitance)
    """
    def __init__(self, Rs, Rct, Q, n):
        self.Rs = Rs
        self.Rct = Rct
        self.Q = Q
        self.n = n
    
    def impedance(self, omega):
        """Calculate total impedance"""
        Z_cpe = 1 / (self.Q * (1j * omega)**self.n)
        Z_parallel = (self.Rct * Z_cpe) / (self.Rct + Z_cpe)
        return self.Rs + Z_parallel

from scipy.optimize import least_squares, differential_evolution

class CircuitFitter:
    """
    Fits experimental EIS data using a hybrid Global (Differential Evolution) 
    + Local (Levenberg-Marquardt) optimization strategy.
    """
    def __init__(self, frequencies, z_real, z_imag):
        self.freq = np.array(frequencies)
        self.omega = 2 * np.pi * self.freq
        self.z_exp = np.array(z_real) + 1j * np.array(z_imag)
    
    def fit_randles(self, initial_guess=None):
        """Fit Randles circuit with hybrid optimization."""
        def residuals_scalar(params):
            model = RandlesCircuit(*params)
            z_m = model.impedance(self.omega)
            return np.sum((np.abs(z_m - self.z_exp) / np.abs(self.z_exp))**2)

        # 1. Global Optimization (Robust Initial Guess)
        bounds = [(0, 1e6), (0, 1e8), (1e-12, 1e-1), (0.2, 1.0)]
        res_global = differential_evolution(residuals_scalar, bounds, tol=0.05)
        
        # 2. Local Refinement
        def residuals_local(params):
            model = RandlesCircuit(*params)
            z_m = model.impedance(self.omega)
            return np.concatenate([
                np.real(z_m - self.z_exp) / np.abs(self.z_exp),
                np.imag(z_m - self.z_exp) / np.abs(self.z_exp)
            ])
            
        res_final = least_squares(residuals_local, res_global.x, 
                                 bounds=([0,0,0,0.1], [np.inf, np.inf, np.inf, 1.0]))
        
        Rs_fit, Rct_fit, Q_fit, n_fit = res_final.x
        model = RandlesCircuit(Rs_fit, Rct_fit, Q_fit, n_fit)
        z_fit = model.impedance(self.omega)
        
        return {
            "Rs": Rs_fit, "Rct": Rct_fit, "Q": Q_fit, "n": n_fit,
            "z_fitted": z_fit, "success": res_final.success
        }
        
        Rs_fit, Rct_fit, Q_fit, n_fit = result.x
        
        # Calculate fitted impedance
        model = RandlesCircuit(Rs_fit, Rct_fit, Q_fit, n_fit)
        z_fit = model.impedance(self.omega)
        
        # Calculate goodness of fit (chi-squared)
        chi_sq = np.sum(np.abs(z_fit - self.z_exp)**2) / len(self.z_exp)
        
        return {
            "Rs": Rs_fit,
            "Rct": Rct_fit,
            "Q": Q_fit,
            "n": n_fit,
            "z_fitted": z_fit,
            "chi_squared": chi_sq,
            "success": result.success
        }

class MultiModelFitter(CircuitFitter):
    """
    Fits multiple models and selects the best one using Akaike Information Criterion (AIC).
    """
    def fit_dual_randles(self, initial_guess=None):
        def residuals_scalar(params):
            model = DualRandlesCircuit(*params)
            z_m = model.impedance(self.omega)
            return np.sum((np.abs(z_m - self.z_exp) / np.abs(self.z_exp))**2)

        # Global Search for 6 parameters: Rs, Rpo, Cc, Rct, Qdl, n_dl
        bounds = [(0, 1e5), (0, 1e7), (1e-11, 1e-3), (0, 1e7), (1e-10, 1e-1), (0.2, 1.0)]
        res_global = differential_evolution(residuals_scalar, bounds, tol=0.08)
        
        def residuals_local(params):
            model = DualRandlesCircuit(*params)
            z_m = model.impedance(self.omega)
            return np.concatenate([
                np.real(z_m - self.z_exp) / np.abs(self.z_exp),
                np.imag(z_m - self.z_exp) / np.abs(self.z_exp)
            ])

        res_final = least_squares(residuals_local, res_global.x, 
                                 bounds=([0]*5 + [0.1], [np.inf]*5 + [1.0]))
        
        # Calculate AIC
        k, n = len(res_final.x), len(self.z_exp) * 2
        rss = np.sum(res_final.fun**2)
        aic = 2*k + n * np.log(rss/n)
        
        model = DualRandlesCircuit(*res_final.x)
        return {
            "params": res_final.x,
            "aic": aic,
            "z_fitted": model.impedance(self.omega),
            "success": res_final.success
        }

    def select_best_model(self):
        """Fits Randles and Dual Randles, selecting the one with lowest AIC."""
        # Simple Randles
        r_fit = self.fit_randles()
        # AIC for Randles
        k_r = 4
        n = len(self.z_exp) * 2
        # Need to recalculate residuals weighted by magnitude if not already
        z_r = r_fit['z_fitted']
        rss_r = np.sum((np.abs(z_r - self.z_exp)/np.abs(self.z_exp))**2)
        aic_r = 2*k_r + n * np.log(rss_r/n)
        
        # Dual Randles
        d_fit = self.fit_dual_randles()
        
        if d_fit['aic'] < aic_r:
            return {"model": "Dual Randles", "data": d_fit, "aic": d_fit['aic']}
        else:
            return {"model": "Randles", "data": r_fit, "aic": aic_r}
