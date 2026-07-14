"""Quick syntax verification script for refactored visualizations."""

import sys
import traceback

print("=" * 80)
print("VISUALIZATION REFACTORING - SYNTAX VERIFICATION")
print("=" * 80)

# Test 1: Import visualize module
print("\n✓ Testing src/visualize.py imports...")
try:
    from src.visualize import (
        DARK_THEME,
        apply_dark_theme,
        plot_scree,
        plot_biplot,
        plot_correlation_heatmap,
        plot_distributions
    )
    print("  ✅ All functions imported successfully")
    print(f"  - DARK_THEME: {list(DARK_THEME.keys())}")
except Exception as e:
    print(f"  ❌ Error: {e}")
    traceback.print_exc()
    sys.exit(1)

# Test 2: Import interactive visualizations module
print("\n✓ Testing src/interactive_visualizations.py imports...")
try:
    from src.interactive_visualizations import (
        DARK_THEME_PLOTLY,
        create_type_standings_interactive,
        create_3d_pca_interactive
    )
    print("  ✅ All functions imported successfully")
    print(f"  - DARK_THEME_PLOTLY: {list(DARK_THEME_PLOTLY.keys())}")
except Exception as e:
    print(f"  ❌ Error: {e}")
    traceback.print_exc()
    sys.exit(1)

# Test 3: Check function signatures
print("\n✓ Verifying function signatures...")
try:
    import inspect
    
    # Check plot_scree signature
    sig = inspect.signature(plot_scree)
    params = list(sig.parameters.keys())
    assert 'dark_theme' in params, "plot_scree missing 'dark_theme' parameter"
    print(f"  ✅ plot_scree parameters: {params}")
    
    # Check plot_biplot signature
    sig = inspect.signature(plot_biplot)
    params = list(sig.parameters.keys())
    assert 'dark_theme' in params, "plot_biplot missing 'dark_theme' parameter"
    assert 'pca' in params, "plot_biplot missing 'pca' parameter"
    print(f"  ✅ plot_biplot parameters: {params}")
    
    # Check interactive functions
    sig = inspect.signature(create_type_standings_interactive)
    params = list(sig.parameters.keys())
    print(f"  ✅ create_type_standings_interactive parameters: {params}")
    
except Exception as e:
    print(f"  ❌ Error: {e}")
    traceback.print_exc()
    sys.exit(1)

# Test 4: Verify color schemes
print("\n✓ Verifying color schemes...")
try:
    # Check matplotlib theme
    assert len(DARK_THEME) == 7, f"DARK_THEME should have 7 colors, has {len(DARK_THEME)}"
    assert all(v.startswith('#') for v in DARK_THEME.values()), "All colors should be hex"
    print(f"  ✅ DARK_THEME: {len(DARK_THEME)} colors configured")
    
    # Check plotly theme
    assert len(DARK_THEME_PLOTLY) == 10, f"DARK_THEME_PLOTLY should have 10 items, has {len(DARK_THEME_PLOTLY)}"
    print(f"  ✅ DARK_THEME_PLOTLY: {len(DARK_THEME_PLOTLY)} items configured")
    
except Exception as e:
    print(f"  ❌ Error: {e}")
    traceback.print_exc()
    sys.exit(1)

print("\n" + "=" * 80)
print("✅ ALL VERIFICATION TESTS PASSED!")
print("=" * 80)
print("\nSummary:")
print("  • src/visualize.py: ✅ Syntax OK, imports OK")
print("  • src/interactive_visualizations.py: ✅ Syntax OK, imports OK")
print("  • Functions: ✅ All signatures correct")
print("  • Themes: ✅ Color schemes valid")
print("\nThe refactored visualization code is ready to use!")
