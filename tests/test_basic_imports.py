import importlib


def test_import_src_modules():
    # Try importing core modules to ensure import-safety
    modules = [
        'src.asset_manager',
        'src.game_manager',
        'src.deployment_manager',
        'src.texture_manager',
        'src.ui_manager',
    ]
    for m in modules:
        mod = importlib.import_module(m)
        assert mod is not None


def test_import_tiiny_and_dino():
    # These modules should be import-safe (not run main loop on import)
    tiiny = importlib.import_module('tiiny_deploy')
    assert tiiny is not None
    dino = importlib.import_module('Dino')
    assert dino is not None
