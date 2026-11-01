from py.nodes.lora_stacker import LoraStackerLM


def test_stacker_trigger_words_are_prompt_ready(monkeypatch):
    trigger_groups = {
        "stylemix": ["stylemix"],
        "character": ["@P4100"],
        "detail": ["detail one, detail two"],
    }
    monkeypatch.setattr(
        "py.nodes.lora_stacker.get_lora_info",
        lambda name: (f"/models/{name}.safetensors", trigger_groups[name]),
    )

    _, trigger_words, _, _ = LoraStackerLM().stack_loras(
        "",
        {
            "__value__": [
                {"active": True, "name": name, "strength": 1.0}
                for name in trigger_groups
            ]
        },
    )

    assert trigger_words == "stylemix, @P4100, detail one, detail two"


def test_stacker_keeps_curve_entries_and_routes_ranges_to_hooks(monkeypatch):
    monkeypatch.setattr(
        "py.nodes.lora_stacker.get_lora_info",
        lambda name: (f"{name}.safetensors", []),
    )
    monkeypatch.setattr(
        "py.nodes.lora_stacker.get_lora_info_absolute",
        lambda name: (f"/models/{name}.safetensors", ["trigger"]),
    )
    previous_hooks = object()
    hook_group = object()
    calls = []
    monkeypatch.setattr(
        "py.nodes.lora_stacker.build_scheduled_hooks",
        lambda entries, previous: calls.append((entries, previous)) or hook_group,
    )
    curve = {"enabled": True}
    stack, triggers, _, hooks = LoraStackerLM().stack_loras(
        "",
        [
            {"active": True, "name": "curve", "strength": 0.6, "curve": curve},
            {"active": True, "name": "range", "strength": 0.8, "scheduled": True, "start": 15, "end": 65},
        ],
        prev_hooks=previous_hooks,
    )

    assert stack == [("curve.safetensors", 0.6, 0.6, curve)]
    assert calls == [([("/models/range.safetensors", 0.8, 15.0, 65.0)], previous_hooks)]
    assert triggers == "trigger"
    assert hooks is hook_group
