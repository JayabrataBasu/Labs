"""Firm engine v0 (DR-031): firms are strings of N binary decisions on an NK landscape; mechanisms are rules applied in order.

Everything in firm state is an integer. Fitness is a sum of integer contributions and is only ever compared, never divided.
"""
ENGINE_ID = "firm"
ENGINE_VERSION = 1
