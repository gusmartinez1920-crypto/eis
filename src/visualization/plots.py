import matplotlib.pyplot as plt
import numpy as np

class EISPlotter:
    """
    Generates Nyquist and Bode plots for EIS data visualization
    """
    
    def __init__(self, frequencies, z_real, z_imag):
        self.freq = np.array(frequencies)
        self.z_real = np.array(z_real)
        self.z_imag = np.array(z_imag)
        self.z_mag = np.sqrt(z_real**2 + z_imag**2)
        self.z_phase = np.arctan2(-z_imag, z_real) * 180 / np.pi
    
    def plot_nyquist(self, z_fit_real=None, z_fit_imag=None, save_path=None):
        """
        Generate Nyquist plot (Z'' vs Z')
        
        Args:
            z_fit_real, z_fit_imag: Fitted data (optional)
            save_path: Path to save figure (optional)
        """
        fig, ax = plt.subplots(figsize=(8, 6))
        
        # Plot experimental data
        ax.plot(self.z_real, -self.z_imag, 'o', 
                markersize=8, markerfacecolor='white', 
                markeredgecolor='blue', markeredgewidth=2,
                label='Experimental')
        
        # Plot fitted data if provided
        if z_fit_real is not None and z_fit_imag is not None:
            ax.plot(z_fit_real, -z_fit_imag, 'r-', 
                    linewidth=2, label='Fitted')
        
        ax.set_xlabel("Z' (Ω)", fontsize=12, fontweight='bold')
        ax.set_ylabel("-Z'' (Ω)", fontsize=12, fontweight='bold')
        ax.set_title("Nyquist Plot", fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.legend(fontsize=10)
        ax.axis('equal')
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        
        return fig, ax
    
    def plot_bode(self, z_fit=None, save_path=None):
        """
        Generate Bode plots (|Z| and Phase vs frequency)
        
        Args:
            z_fit: Complex fitted impedance (optional)
            save_path: Path to save figure (optional)
        """
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8, 8))
        
        # Magnitude plot
        ax1.loglog(self.freq, self.z_mag, 'o', 
                   markersize=8, markerfacecolor='white',
                   markeredgecolor='blue', markeredgewidth=2,
                   label='Experimental')
        
        if z_fit is not None:
            z_fit_mag = np.abs(z_fit)
            ax1.loglog(self.freq, z_fit_mag, 'r-', 
                      linewidth=2, label='Fitted')
        
        ax1.set_xlabel("Frequency (Hz)", fontsize=12, fontweight='bold')
        ax1.set_ylabel("|Z| (Ω)", fontsize=12, fontweight='bold')
        ax1.set_title("Bode Magnitude Plot", fontsize=14, fontweight='bold')
        ax1.grid(True, which='both', alpha=0.3)
        ax1.legend(fontsize=10)
        
        # Phase plot
        ax2.semilogx(self.freq, self.z_phase, 'o',
                     markersize=8, markerfacecolor='white',
                     markeredgecolor='blue', markeredgewidth=2,
                     label='Experimental')
        
        if z_fit is not None:
            z_fit_phase = np.arctan2(-np.imag(z_fit), np.real(z_fit)) * 180 / np.pi
            ax2.semilogx(self.freq, z_fit_phase, 'r-',
                        linewidth=2, label='Fitted')
        
        ax2.set_xlabel("Frequency (Hz)", fontsize=12, fontweight='bold')
        ax2.set_ylabel("Phase (degrees)", fontsize=12, fontweight='bold')
        ax2.set_title("Bode Phase Plot", fontsize=14, fontweight='bold')
        ax2.grid(True, which='both', alpha=0.3)
        ax2.legend(fontsize=10)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        
        return fig, (ax1, ax2)
    
    def export_for_origin(self, filename, z_fit=None):
        """
        Export data in CSV format compatible with Origin
        
        Args:
            filename: Output CSV file path
            z_fit: Complex fitted impedance (optional)
        """
        import csv
        
        with open(filename, 'w', newline='') as f:
            writer = csv.writer(f)
            
            if z_fit is None:
                writer.writerow(['Frequency_Hz', 'Z_real_ohm', 'Z_imag_ohm', 'Z_mag_ohm', 'Phase_deg'])
                for i in range(len(self.freq)):
                    writer.writerow([self.freq[i], self.z_real[i], self.z_imag[i], 
                                   self.z_mag[i], self.z_phase[i]])
            else:
                writer.writerow(['Frequency_Hz', 'Z_real_exp', 'Z_imag_exp', 
                               'Z_real_fit', 'Z_imag_fit', 'Z_mag_exp', 'Phase_exp'])
                for i in range(len(self.freq)):
                    writer.writerow([self.freq[i], self.z_real[i], self.z_imag[i],
                                   np.real(z_fit[i]), np.imag(z_fit[i]),
                                   self.z_mag[i], self.z_phase[i]])

if __name__ == "__main__":
    # Test with sample data
    freq = np.logspace(5, -2, 30)
    omega = 2 * np.pi * freq
    
    # Simulate Randles circuit
    Rs, Rct, C = 10, 100, 1e-5
    Z = Rs + Rct / (1 + 1j * omega * Rct * C)
    
    plotter = EISPlotter(freq, np.real(Z), np.imag(Z))
    
    # Generate plots
    fig_nyq, _ = plotter.plot_nyquist(save_path='data/processed/nyquist_test.png')
    fig_bode, _ = plotter.plot_bode(save_path='data/processed/bode_test.png')
    
    # Export data
    plotter.export_for_origin('data/processed/eis_for_origin.csv')
    
    print("=== Visualization Test ===")
    print("Nyquist plot saved to: data/processed/nyquist_test.png")
    print("Bode plot saved to: data/processed/bode_test.png")
    print("Origin data exported to: data/processed/eis_for_origin.csv")
    
    plt.show()
