#!/bin/bash
/home/user/v/bin/python "$@" 2>&1 | grep -v "^Fra\|Saved\|Time:\|Deprec\|use_nodes\|^$"
