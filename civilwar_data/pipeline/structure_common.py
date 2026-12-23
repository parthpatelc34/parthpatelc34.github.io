"""Shared helpers for the structure_*.py scripts (STRUCTURE_DESIGN.md).

Node id scheme, matching structure_army.py (P1), which uses the legacy id:
  - a node that wraps a legacy command:  node_id_for_command(command_id) == command_id ('C...')
  - a node that wraps a legacy unit:     node_id_for_unit(unit_id) == unit_id ('U...')
  - any other new node (no legacy row):  node_id_for_key(kind, key) = 'N' + sha1(key|kind|key)[:10]
P1 also writes army_org_node.rep_node_id (duplicate legacy commands folded onto one
representative); map node ids through it when joining.
"""
import hashlib

def _h(s):
    return hashlib.sha1(s.encode('utf-8')).hexdigest()[:10]

def node_id_for_command(command_id):
    return command_id or ''

def node_id_for_unit(unit_id):
    return unit_id or ''

def node_id_for_key(kind, key):
    return 'N' + _h('key|' + kind + '|' + key)

ECHELON_RANK = {'company': 1, 'battery': 1, 'battalion': 2, 'regiment': 3, 'brigade': 4,
                'division': 5, 'corps': 6, 'wing': 6, 'army': 7, 'district': 7,
                'department': 8, 'military_division': 9}
