ELEVATOR_TYPES = ["客梯", "货梯", "消防梯", "观光梯"]
MAINTAIN_TYPES = ["月保", "季保", "年检", "大修"]
FAULT_LEVELS = ["轻微", "一般", "严重"]
ELEVATOR_STATUS_NORMAL = "正常"
ELEVATOR_STATUS_FAULT = "故障中"


def validate_elevator_type(elevator_type):
    if elevator_type not in ELEVATOR_TYPES:
        raise ValueError(f"电梯类型必须是以下之一: {', '.join(ELEVATOR_TYPES)}")


def validate_maintain_type(maintain_type):
    if maintain_type not in MAINTAIN_TYPES:
        raise ValueError(f"维保类型必须是以下之一: {', '.join(MAINTAIN_TYPES)}")


def validate_fault_level(fault_level):
    if fault_level not in FAULT_LEVELS:
        raise ValueError(f"故障级别必须是以下之一: {', '.join(FAULT_LEVELS)}")


def validate_floors(floors):
    try:
        f = int(floors)
        if f <= 0:
            raise ValueError()
    except (ValueError, TypeError):
        raise ValueError("楼层数必须是正整数")


def validate_cost(cost):
    try:
        c = int(cost)
        if c < 0:
            raise ValueError()
    except (ValueError, TypeError):
        raise ValueError("费用必须是非负整数")
