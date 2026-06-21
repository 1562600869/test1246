import sys
import argparse
from models import ELEVATOR_TYPES, MAINTAIN_TYPES, FAULT_LEVELS
from elevator_manager import (
    add_elevator,
    add_maintain,
    add_fault,
    add_repair,
    monthly_faults,
    elevator_stats,
)


def main():
    parser = argparse.ArgumentParser(description="电梯维保与故障记录管理工具")
    subparsers = parser.add_subparsers(dest="command", help="可用命令")

    add_parser = subparsers.add_parser("add-elevator", help="添加电梯")
    add_parser.add_argument("elevator_id", help="电梯编号")
    add_parser.add_argument("name", help="电梯名称")
    add_parser.add_argument("--floors", required=True, help="楼层数")
    add_parser.add_argument("--type", required=True, choices=ELEVATOR_TYPES, help="电梯类型：客梯/货梯/消防梯/观光梯")

    maintain_parser = subparsers.add_parser("maintain", help="添加维保记录")
    maintain_parser.add_argument("elevator_id", help="电梯编号")
    maintain_parser.add_argument("--date", required=True, help="维保日期，格式：YYYY-MM-DD")
    maintain_parser.add_argument("--technician", required=True, help="维保人员")
    maintain_parser.add_argument("--type", required=True, choices=MAINTAIN_TYPES, help="维保类型：月保/季保/年检/大修")
    maintain_parser.add_argument("--cost", required=True, help="维保费用（整数分）")

    fault_parser = subparsers.add_parser("fault", help="上报故障")
    fault_parser.add_argument("elevator_id", help="电梯编号")
    fault_parser.add_argument("--date", required=True, help="故障日期，格式：YYYY-MM-DD")
    fault_parser.add_argument("--desc", required=True, help="故障描述")
    fault_parser.add_argument("--level", required=True, choices=FAULT_LEVELS, help="故障级别：轻微/一般/严重")

    repair_parser = subparsers.add_parser("repair", help="维修完成")
    repair_parser.add_argument("elevator_id", help="电梯编号")
    repair_parser.add_argument("--date", required=True, help="维修日期，格式：YYYY-MM-DD")
    repair_parser.add_argument("--result", required=True, help="维修结果")

    monthly_parser = subparsers.add_parser("monthly-faults", help="某月故障统计")
    monthly_parser.add_argument("--month", required=True, help="月份，格式：YYYY-MM")

    stats_parser = subparsers.add_parser("elevator-stats", help="电梯统计")
    stats_parser.add_argument("elevator_id", help="电梯编号")

    args = parser.parse_args()

    if args.command is None:
        parser.print_help()
        sys.exit(1)

    try:
        if args.command == "add-elevator":
            add_elevator(args.elevator_id, args.name, args.floors, args.type)
        elif args.command == "maintain":
            add_maintain(args.elevator_id, args.date, args.technician, args.type, args.cost)
        elif args.command == "fault":
            add_fault(args.elevator_id, args.date, args.desc, args.level)
        elif args.command == "repair":
            add_repair(args.elevator_id, args.date, args.result)
        elif args.command == "monthly-faults":
            monthly_faults(args.month)
        elif args.command == "elevator-stats":
            elevator_stats(args.elevator_id)
    except ValueError as e:
        print(f"错误：{e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
