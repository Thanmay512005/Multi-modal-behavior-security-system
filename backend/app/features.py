FEATURES = ('key_interval_mean_ms','key_interval_std_ms','key_hold_mean_ms','key_hold_std_ms','key_interval_cv','mouse_speed_mean_px_s','mouse_speed_std_px_s','mouse_direction_changes','mouse_click_interval_ms','mouse_click_rate_min','mouse_path_efficiency','mouse_idle_ratio')
KEYBOARD = FEATURES[:5]
MOUSE = FEATURES[5:]

def validate_features(values):
    if set(values) != set(FEATURES):
        raise ValueError('Feature schema mismatch')
    clean = {k: float(values[k]) for k in FEATURES}
    if any(abs(v) > 1000000 for v in clean.values()):
        raise ValueError('Feature value outside accepted range')
    if clean['mouse_idle_ratio'] < 0 or clean['mouse_idle_ratio'] > 1:
        raise ValueError('Invalid mouse idle ratio')
    if clean['mouse_path_efficiency'] < 0 or clean['mouse_path_efficiency'] > 1:
        raise ValueError('Invalid path efficiency')
    return clean
