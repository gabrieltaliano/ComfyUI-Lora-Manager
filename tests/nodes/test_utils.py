import logging
import copy

from py.nodes.utils import nunchaku_load_lora


class _DummyTransformer:
    pass


class _DummyModelConfig:
    def __init__(self):
        self.unet_config = {"in_channels": 4}


class _DummyDiffusionModel:
    def __init__(self):
        self.model = _DummyTransformer()
        self.loras = []


class _DummyModelWrapper:
    def __init__(self):
        self.diffusion_model = _DummyDiffusionModel()
        self.model_config = _DummyModelConfig()


class _DummyModel:
    def __init__(self):
        self.model = _DummyModelWrapper()

    def clone(self):
        return copy.deepcopy(self)


def test_nunchaku_load_lora_skips_missing_lora(monkeypatch, caplog):
    import folder_paths  # pyright: ignore[reportMissingImports]

    dummy_model = _DummyModel()

    monkeypatch.setattr(folder_paths, "get_full_path", lambda *_args, **_kwargs: None, raising=False)

    with caplog.at_level(logging.WARNING):
        result_model = nunchaku_load_lora(dummy_model, "missing_lora", 0.5)

    assert result_model is dummy_model
    assert dummy_model.model.diffusion_model.loras == []
    assert "missing_lora" in caplog.text


class _FakeHooks:
    def __init__(self, keyframes=None):
        self.keyframes = keyframes

    def clone(self):
        return _FakeHooks(self.keyframes)

    def clone_and_combine(self, other):
        return [self, other]

    def set_keyframes_on_hooks(self, keyframes):
        self.keyframes = keyframes


class _FakeKeyframeGroup(list):
    add = list.append


def test_build_scheduled_hooks_holds_strength_between_start_and_end(monkeypatch):
    import pytest
    from py.nodes import utils

    monkeypatch.setattr(utils.comfy.hooks, "HookGroup", _FakeHooks)
    monkeypatch.setattr(utils.comfy.hooks, "HookKeyframeGroup", _FakeKeyframeGroup)
    monkeypatch.setattr(utils.comfy.hooks, "HookKeyframe", lambda strength, start_percent: (strength, start_percent))
    monkeypatch.setattr(utils.comfy.hooks, "create_hook_lora", lambda lora, strength_model, strength_clip: _FakeHooks())
    monkeypatch.setattr(utils.comfy.utils, "load_torch_file", lambda path, safe_load=True: {})

    _, lora_hooks = utils.build_scheduled_hooks([("/abs/a.safetensors", 0.8, 20.0, 80.0)])
    assert lora_hooks.keyframes == [(0.0, 0.0), (1.0, 0.2), (0.0, 0.8)]

    _, lora_hooks = utils.build_scheduled_hooks([("/abs/a.safetensors", 0.8, 0.0, 100.0)])
    assert lora_hooks.keyframes == [(1.0, 0.0)]

    with pytest.raises(ValueError, match="start < end"):
        utils.build_scheduled_hooks([("/abs/a.safetensors", 0.8, 60.0, 40.0)])
