"""
Vocal Separation Quality Metrics
Functions to calculate separation quality indicators
"""

import logging
from typing import Optional

import numpy as np

logger = logging.getLogger(__name__)


def calculate_snr(
    vocal: np.ndarray,
    instrumental: np.ndarray,
) -> float:
    """
    Calculate Signal-to-Noise Ratio (SNR) in dB.

    SNR estimates how much the vocal signal stands out from
    the instrumental/remaining signal. Higher is better.

    Args:
        vocal: Vocal track audio array
        instrumental: Instrumental track audio array

    Returns:
        SNR in decibels (dB)
    """
    try:
        # Ensure same length
        min_len = min(len(vocal), len(instrumental))
        vocal = vocal[:min_len]
        instrumental = instrumental[:min_len]
        
        # Calculate signal power (vocal)
        signal_power = np.mean(vocal ** 2)
        
        # Calculate noise power (instrumental)
        noise_power = np.mean(instrumental ** 2)
        
        # Avoid division by zero
        if noise_power == 0:
            logger.warning("Noise power is zero, returning maximum SNR")
            return 100.0  # Perfect SNR
        
        # Calculate SNR in dB
        snr = 10 * np.log10(signal_power / noise_power)
        
        return float(snr)
        
    except Exception as e:
        logger.error(f"Error calculating SNR: {str(e)}")
        return 0.0


def calculate_energy_ratio(
    vocal: np.ndarray,
    instrumental: np.ndarray,
) -> float:
    """
    Calculate energy ratio between vocal and instrumental.

    Energy ratio indicates the balance between vocal and
    instrumental energy. Values around 1.0 indicate good balance.

    Args:
        vocal: Vocal track audio array
        instrumental: Instrumental track audio array

    Returns:
        Energy ratio (vocal_energy / instrumental_energy)
    """
    try:
        # Ensure same length
        min_len = min(len(vocal), len(instrumental))
        vocal = vocal[:min_len]
        instrumental = instrumental[:min_len]
        
        # Calculate RMS energy
        vocal_rms = np.sqrt(np.mean(vocal ** 2))
        instrumental_rms = np.sqrt(np.mean(instrumental ** 2))
        
        # Avoid division by zero
        if instrumental_rms == 0:
            logger.warning("Instrumental RMS is zero, returning maximum ratio")
            return float('inf')
        
        # Calculate ratio
        ratio = vocal_rms / instrumental_rms
        
        return float(ratio)
        
    except Exception as e:
        logger.error(f"Error calculating energy ratio: {str(e)}")
        return 0.0


def calculate_sdr(
    vocal: np.ndarray,
    instrumental: np.ndarray,
    original: Optional[np.ndarray] = None,
) -> float:
    """
    Calculate Signal-to-Distortion Ratio (SDR) in dB.

    SDR measures the quality of separated signals compared
    to the original. Higher is better.

    Args:
        vocal: Separated vocal track
        instrumental: Separated instrumental track
        original: Original audio (optional, for reference)

    Returns:
        SDR in decibels (dB)
    """
    try:
        if original is None:
            # If no original, use combined signal as reference
            # Ensure same length
            min_len = min(len(vocal), len(instrumental))
            vocal = vocal[:min_len]
            instrumental = instrumental[:min_len]
            
            # Reconstruct original (approximate)
            original = vocal + instrumental
        
        # Ensure all same length
        min_len = min(len(vocal), len(instrumental), len(original))
        vocal = vocal[:min_len]
        instrumental = instrumental[:min_len]
        original = original[:min_len]
        
        # Calculate SDR for vocal
        target = vocal
        estimate = original - instrumental  # Original minus instrumental ≈ vocal
        
        # Calculate distortion
        distortion = estimate - target
        
        # SDR = 10 * log10(energy(target) / energy(distortion))
        target_power = np.mean(target ** 2)
        distortion_power = np.mean(distortion ** 2)
        
        if distortion_power == 0:
            logger.warning("Distortion power is zero, returning maximum SDR")
            return 100.0
        
        sdr = 10 * np.log10(target_power / distortion_power)
        
        return float(sdr)
        
    except Exception as e:
        logger.error(f"Error calculating SDR: {str(e)}")
        return 0.0


def calculate_spectral_convergence(
    vocal: np.ndarray,
    instrumental: np.ndarray,
    n_fft: int = 2048,
    hop_length: int = 512,
) -> float:
    """
    Calculate spectral convergence between vocal and instrumental.

    Spectral convergence measures how different the spectral
    characteristics are. Lower is better.

    Args:
        vocal: Vocal track audio array
        instrumental: Instrumental track audio array
        n_fft: FFT size
        hop_length: Hop length for STFT

    Returns:
        Spectral convergence value
    """
    try:
        import librosa
        
        # Ensure same length
        min_len = min(len(vocal), len(instrumental))
        vocal = vocal[:min_len]
        instrumental = instrumental[:min_len]
        
        # Compute STFT
        vocal_stft = librosa.stft(vocal, n_fft=n_fft, hop_length=hop_length)
        instrumental_stft = librosa.stft(instrumental, n_fft=n_fft, hop_length=hop_length)
        
        # Compute magnitude spectra
        vocal_mag = np.abs(vocal_stft)
        instrumental_mag = np.abs(instrumental_stft)
        
        # Normalize
        vocal_mag = vocal_mag / (np.sum(vocal_mag) + 1e-10)
        instrumental_mag = instrumental_mag / (np.sum(instrumental_mag) + 1e-10)
        
        # Calculate L2 distance
        distance = np.sqrt(np.sum((vocal_mag - instrumental_mag) ** 2))
        
        return float(distance)
        
    except Exception as e:
        logger.error(f"Error calculating spectral convergence: {str(e)}")
        return float('inf')