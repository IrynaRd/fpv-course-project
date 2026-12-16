from pathlib import Path

import yaml

CONFIG = Path(__file__).parent.parent / 'config'


def load(name):
    return yaml.safe_load((CONFIG / name).read_text())


def test_variant_44_values():
    params = load('mission_params.yaml')
    assert params['planner']['ros__parameters']['safety_margin'] == 0.8
    assert params['path_follower']['ros__parameters']['max_speed'] == 0.7
    assert params['mission_manager']['ros__parameters']['goal_tolerance'] == 0.20


def test_smoothing_experiments():
    for mode in ('disabled', 'one_iteration', 'changes_cease'):
        data = load(f'experiments/smoothing_{mode}.yaml')
        assert data['planner']['ros__parameters']['smoothing_mode'] == mode
