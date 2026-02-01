import numpy as np
from scipy.integrate import simpson

class KramersKronigValidator:
    """
    Implements Kramers-Kronig (K-K) transforms for EIS data validation.
    These transforms verify causality, linearity, and stability of the system.
    """
    
from scipy.optimize import least_squares

class KramersKronigValidator:
    """
    Implementa a validação de dados EIS via consistência linear (Lin-KK).
    Usa um modelo de circuitos Voigt (RC em série) para verificar se os dados
    obedecem aos princípios de causalidade, linearidade e estabilidade.
    """
    
    def __init__(self, frequencies, z_real, z_imag):
        self.freq = np.array(frequencies)
        self.omega = 2 * np.pi * self.freq
        self.z_exp = np.array(z_real) + 1j * np.array(z_imag)
        
    def _voigt_model(self, params, omega):
        """Modelo: R0 + sum( Ri / (1 + j*omega*Ri*Ci) )"""
        R0 = params[0]
        # Restantes são pares Ri, tau_i (onde tau_i = Ri*Ci)
        n_elements = (len(params) - 1) // 2
        z = np.full_like(omega, R0, dtype=complex)
        
        for i in range(n_elements):
            Ri = params[1 + i*2]
            tau_i = params[2 + i*2]
            z += Ri / (1 + 1j * omega * tau_i)
        return z

    def validate(self, n_elements=None, tolerance=0.10):
        """
        Realiza a validação Lin-KK.
        
        Args:
            n_elements: Número de elementos Voigt (padrão: frequências por década + 1)
            tolerance: Tolerância para erro médio percentual
        """
        # Estima número de elementos ideal (M) se não fornecido
        if n_elements is None:
            decades = np.log10(self.freq.max() / self.freq.min())
            n_elements = int(decades * 1.5) + 2

        # Chute inicial: R0 = min(Z_real), Ri = (max-min)/M, tau_i espalhados na faixa
        R0_init = np.min(np.real(self.z_exp))
        Ri_init = (np.max(np.real(self.z_exp)) - R0_init) / n_elements
        
        tau_range = 1 / self.omega
        tau_inits = np.logspace(np.log10(tau_range.min()), np.log10(tau_range.max()), n_elements)
        
        initial_guess = [R0_init]
        for t in tau_inits:
            initial_guess.extend([Ri_init, t])
            
        def residuals(params):
            z_model = self._voigt_model(params, self.omega)
            res = np.concatenate([
                np.real(z_model - self.z_exp) / np.abs(self.z_exp),
                np.imag(z_model - self.z_exp) / np.abs(self.z_exp)
            ])
            return res

        # Ajuste CNLLS (Complex Nonlinear Least Squares)
        bounds = ([0] * len(initial_guess), [np.inf] * len(initial_guess))
        res = least_squares(residuals, initial_guess, bounds=bounds, xtol=1e-6)
        
        z_fitted = self._voigt_model(res.x, self.omega)
        
        # Cálculo de Erros Residuais
        res_real = (np.real(self.z_exp) - np.real(z_fitted)) / np.abs(self.z_exp)
        res_imag = (np.imag(self.z_exp) - np.imag(z_fitted)) / np.abs(self.z_exp)
        
        avg_error = np.mean(np.abs(np.concatenate([res_real, res_imag])))
        is_valid = avg_error < tolerance

        return {
            "is_valid": is_valid,
            "avg_error": avg_error,
            "avg_error_real": np.mean(np.abs(res_real)),
            "avg_error_imag": np.mean(np.abs(res_imag)),
            "residuals_real": res_real,
            "residuals_imag": res_imag,
            "z_reconstructed": z_fitted,
            "message": "Dados válidos (Consistência K-K confirmada via Lin-KK)" if is_valid 
                       else "ALERTA: Inconsistência detectada (Possível instabilidade ou sistema não-linear)"
        }

if __name__ == "__main__":
    # Test with synthetic data
    freq = np.logspace(5, -2, 20)
    z_real = 10 + 100 / (1 + (2*np.pi*freq*0.001)**2)
    z_imag = -100 * (2*np.pi*freq*0.001) / (1 + (2*np.pi*freq*0.001)**2)
    
    validator = KramersKronigValidator(freq, z_real, z_imag)
    result = validator.validate()
    
    print("=== Kramers-Kronig Validation Test ===")
    print(f"Valid: {result['is_valid']}")
    print(f"Error Real: {result['avg_error_real']:.4f}")
    print(f"Error Imag: {result['avg_error_imag']:.4f}")
    print(result['message'])
