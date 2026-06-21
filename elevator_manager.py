import json
import os
import time
import fcntl
from models import (
    validate_elevator_type,
    validate_maintain_type,
    validate_fault_level,
    validate_floors,
    validate_cost,
    ELEVATOR_STATUS_NORMAL,
    ELEVATOR_STATUS_FAULT,
)

DATA_FILE = os.path.expanduser("~/.elevator_mgr.json")
LOCK_FILE = os.path.expanduser("~/.elevator_mgr.lock")


def _load_data():
    if not os.path.exists(DATA_FILE):
        return {"elevators": {}, "maintains": [], "faults": [], "repairs": []}
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def _save_data(data):
    tmp_file = DATA_FILE + ".tmp"
    with open(tmp_file, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(tmp_file, DATA_FILE)


def _acquire_lock():
    lock_fd = open(LOCK_FILE, "w")
    fcntl.flock(lock_fd, fcntl.LOCK_EX)
    return lock_fd


def _release_lock(lock_fd):
    fcntl.flock(lock_fd, fcntl.LOCK_UN)
    lock_fd.close()


def add_elevator(elevator_id, name, floors, elevator_type):
    validate_floors(floors)
    validate_elevator_type(elevator_type)

    lock_fd = _acquire_lock()
    try:
        data = _load_data()
        if elevator_id in data["elevators"]:
            raise ValueError(f"电梯 {elevator_id} 已存在")

        data["elevators"][elevator_id] = {
            "id": elevator_id,
            "name": name,
            "floors": int(floors),
            "type": elevator_type,
            "status": ELEVATOR_STATUS_NORMAL,
        }
        _save_data(data)
        print(f"电梯 {elevator_id}({name}) 添加成功")
    finally:
        _release_lock(lock_fd)


def add_maintain(elevator_id, date, technician, maintain_type, cost):
    validate_maintain_type(maintain_type)
    validate_cost(cost)

    lock_fd = _acquire_lock()
    try:
        data = _load_data()
        if elevator_id not in data["elevators"]:
            raise ValueError(f"电梯 {elevator_id} 不存在")

        elevator = data["elevators"][elevator_id]
        if elevator["status"] != ELEVATOR_STATUS_NORMAL:
            raise ValueError(f"电梯 {elevator_id} 当前状态为 {elevator['status']}，只有正常状态才能做维保")

        record = {
            "elevator_id": elevator_id,
            "date": date,
            "technician": technician,
            "type": maintain_type,
            "cost": int(cost),
        }
        data["maintains"].append(record)
        _save_data(data)
        print(f"电梯 {elevator_id} 维保记录添加成功")
    finally:
        _release_lock(lock_fd)


def add_fault(elevator_id, date, desc, level):
    validate_fault_level(level)

    lock_fd = _acquire_lock()
    try:
        data = _load_data()
        if elevator_id not in data["elevators"]:
            raise ValueError(f"电梯 {elevator_id} 不存在")

        elevator = data["elevators"][elevator_id]
        if elevator["status"] == ELEVATOR_STATUS_FAULT:
            raise ValueError(f"电梯 {elevator_id} 当前已处于故障中状态")

        fault_record = {
            "elevator_id": elevator_id,
            "date": date,
            "desc": desc,
            "level": level,
            "repaired": False,
        }
        data["faults"].append(fault_record)
        data["elevators"][elevator_id]["status"] = ELEVATOR_STATUS_FAULT
        _save_data(data)
        print(f"电梯 {elevator_id} 故障已上报，状态已更新为故障中")
    finally:
        _release_lock(lock_fd)


def add_repair(elevator_id, date, result):
    lock_fd = _acquire_lock()
    try:
        data = _load_data()
        if elevator_id not in data["elevators"]:
            raise ValueError(f"电梯 {elevator_id} 不存在")

        elevator = data["elevators"][elevator_id]
        if elevator["status"] != ELEVATOR_STATUS_FAULT:
            raise ValueError(f"电梯 {elevator_id} 当前状态为 {elevator['status']}，只有故障中才能维修完成")

        pending_fault = None
        for fault in reversed(data["faults"]):
            if fault["elevator_id"] == elevator_id and not fault["repaired"]:
                pending_fault = fault
                break

        if pending_fault is None:
            raise ValueError(f"未找到电梯 {elevator_id} 的待修复故障记录")

        pending_fault["repaired"] = True
        repair_record = {
            "elevator_id": elevator_id,
            "date": date,
            "result": result,
            "fault_desc": pending_fault["desc"],
        }
        data["repairs"].append(repair_record)
        data["elevators"][elevator_id]["status"] = ELEVATOR_STATUS_NORMAL
        _save_data(data)
        print(f"电梯 {elevator_id} 维修完成，状态已恢复为正常")
    finally:
        _release_lock(lock_fd)


def monthly_faults(month):
    data = _load_data()
    stats = {"轻微": 0, "一般": 0, "严重": 0}

    for fault in data["faults"]:
        if fault["date"].startswith(month):
            if fault["level"] in stats:
                stats[fault["level"]] += 1

    print(f"{month} 月各故障级别统计：")
    for level, count in stats.items():
        print(f"  {level}: {count} 次")

    total = sum(stats.values())
    print(f"  总计: {total} 次")


def elevator_stats(elevator_id):
    data = _load_data()
    if elevator_id not in data["elevators"]:
        raise ValueError(f"电梯 {elevator_id} 不存在")

    elevator = data["elevators"][elevator_id]
    maintain_count = sum(1 for m in data["maintains"] if m["elevator_id"] == elevator_id)
    fault_count = sum(1 for f in data["faults"] if f["elevator_id"] == elevator_id)

    print(f"电梯 {elevator_id}({elevator['name']}) 统计：")
    print(f"  类型: {elevator['type']}")
    print(f"  楼层: {elevator['floors']} 层")
    print(f"  当前状态: {elevator['status']}")
    print(f"  维保次数: {maintain_count} 次")
    print(f"  故障次数: {fault_count} 次")
