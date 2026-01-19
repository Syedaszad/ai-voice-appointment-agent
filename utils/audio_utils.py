"""
Audio conversion utilities (replacement for audioop in Python 3.13+).
"""
import struct


def ulaw2lin(ulaw_data: bytes, sample_width: int) -> bytes:
    """
    Convert μ-law encoded audio to linear PCM.
    
    Args:
        ulaw_data: μ-law encoded audio bytes
        sample_width: Sample width in bytes (2 for 16-bit)
    
    Returns:
        Linear PCM audio bytes
    """
    if sample_width != 2:
        raise ValueError("Only 16-bit (2 bytes) sample width is supported")
    
    pcm_samples = []
    for ulaw_byte in ulaw_data:
        # μ-law to linear conversion
        ulaw_byte = ~ulaw_byte
        sign = (ulaw_byte & 0x80)
        exponent = (ulaw_byte & 0x70) >> 4
        mantissa = (ulaw_byte & 0x0F) | 0x10
        
        sample = mantissa << (exponent + 2)
        sample = sample - 0x84 << (exponent - 1)
        
        if sign != 0:
            sample = -sample
        
        # Clamp to 16-bit range
        sample = max(-32768, min(32767, sample))
        pcm_samples.append(sample)
    
    # Convert to bytes (little-endian, 16-bit)
    return struct.pack(f'<{len(pcm_samples)}h', *pcm_samples)


def lin2ulaw(pcm_data: bytes, sample_width: int) -> bytes:
    """
    Convert linear PCM audio to μ-law encoded.
    
    Args:
        pcm_data: Linear PCM audio bytes
        sample_width: Sample width in bytes (2 for 16-bit)
    
    Returns:
        μ-law encoded audio bytes
    """
    if sample_width != 2:
        raise ValueError("Only 16-bit (2 bytes) sample width is supported")
    
    # Unpack 16-bit samples (little-endian)
    samples = struct.unpack(f'<{len(pcm_data)//2}h', pcm_data)
    
    ulaw_bytes = []
    for sample in samples:
        # Clamp to 16-bit range
        sample = max(-32768, min(32767, sample))
        
        # Get sign
        sign = 0x80 if sample < 0 else 0x00
        if sample < 0:
            sample = -sample
        
        # Add bias
        sample += 0x84
        
        # Find exponent
        exponent = 0
        temp = sample >> 7
        while temp > 0:
            exponent += 1
            temp >>= 1
        
        # Clamp exponent
        if exponent > 7:
            exponent = 7
        
        # Calculate mantissa
        mantissa = (sample >> (exponent + 3)) & 0x0F
        
        # Combine into μ-law byte
        ulaw_byte = ~(sign | (exponent << 4) | mantissa)
        ulaw_bytes.append(ulaw_byte & 0xFF)
    
    return bytes(ulaw_bytes)






