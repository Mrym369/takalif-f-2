# =============================================================================
# تمرین: حل مسئله روشنایی (عامل سوئیچ نور) در محیط ۳×۳
#        با استفاده از الگوریتم جستجوی عمقی (DFS)
# درس: مبانی هوش مصنوعی - جلسه پنجم (جستجوی ناآگاهانه / جستجوی عمقی)
#
# شرح مسئله:
#   - محیطی ۳×۳ با ۹ خانه که هر خانه یک چراغ دارد (روشن یا خاموش).
#   - عامل سوئیچ نور می‌خواهد همه چراغ‌های خانه‌های محیط را روشن کند (هدف).
#   - در هر وضعیت خانه یا روشن است یا خاموش:
#       * اگر خاموش بود  ⇒ عامل فعالیت Turn-on را اجرا می‌کند.
#       * در غیر این صورت ⇒ عامل فعالیت حرکت به خانه بعدی (خانه‌های
#         همسایه: بالا/پایین/چپ/راست) را اجرا می‌کند.
# =============================================================================

import sys

# نمایش درست متون فارسی و اعداد فارسی در کنسول ویندوز
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

N = 3                      # محیط ۳×۳
NUM_CELLS = N * N          # تعداد خانه‌ها = ۹ (خانه‌ها از ۰ تا ۸ شماره‌گذاری شده‌اند)


# -----------------------------------------------------------------------------
# ساختار داده گره (Node) - مطابق ساختمان داده Node مورد استفاده در جلسه پنجم
#   position : موضع عامل (عدد ۰ تا ۸، ردیف = position // 3 و ستون = position % 3)
#   state    : وضعیت چراغ‌های محیط (تاپل ۹ تایی؛ 1 = روشن، 0 = خاموش)
#   parent   : گره والد - برای استخراج جواب در انتها (پیوندهای node.parent)
#   action   : اقدامی که با آن این حالت ساخته شد (Turn-on یا Move-...)
#   num_node : شماره گره تولیدشده
# -----------------------------------------------------------------------------
class Node:
    def __init__(self, position, state, parent=None, action=None, num_node=0):
        self.position = position
        self.state = state
        self.parent = parent
        self.action = action
        self.num_node = num_node


# -----------------------------------------------------------------------------
# آزمون هدف: همه چراغ‌های خانه‌های محیط روشن باشند
# -----------------------------------------------------------------------------
def is_goal(state):
    return all(light == 1 for light in state)


# -----------------------------------------------------------------------------
# خانه‌های همسایه (بالا/پایین/چپ/راست) یک خانه در محیط ۳×۳
# -----------------------------------------------------------------------------
def neighbors(position):
    row, col = divmod(position, N)
    result = []
    for dr, dc, name in ((-1, 0, "Up"), (1, 0, "Down"), (0, -1, "Left"), (0, 1, "Right")):
        r, c = row + dr, col + dc
        if 0 <= r < N and 0 <= c < N:
            result.append((r * N + c, name))
    return result


# -----------------------------------------------------------------------------
# تولید پسین‌ها - بر اساس بیانیه مسئله:
#   - اگر خانه جاری خاموش باشد ⇒ اقدام Turn-on
#     (چراغ همان خانه روشن می‌شود و عامل سر جایش می‌ماند)
#   - اگر خانه جاری روشن باشد  ⇒ اقدام حرکت به خانه بعدی
#     (خانه‌های همسایه در محیط ۳×۳)
#   ترتیب اقدامات: Turn-on ، سپس Move به ترتیب Up, Down, Left, Right
# -----------------------------------------------------------------------------
def generate_successors(node):
    successors = []
    lights = list(node.state)

    if lights[node.position] == 0:
        # خاموش است ⇒ فعالیت Turn-on
        new_lights = list(lights)
        new_lights[node.position] = 1
        successors.append(Node(node.position, tuple(new_lights),
                               parent=node, action="Turn-on"))
    else:
        # روشن است ⇒ فعالیت حرکت به خانه بعدی (خانه‌های همسایه)
        for nxt, direction in neighbors(node.position):
            successors.append(Node(nxt, node.state,
                                   parent=node, action="Move-" + direction))
    return successors


# -----------------------------------------------------------------------------
# تابع جستجوی عمقی (DFS)
#
# شرح الگوریتم (بر اساس جلسه پنجم):
#   1- ریشه (حالت اولیه) را در مرز f قرار بده
#   2- تا وقتی f خالی نیست:
#        - گره را از f (پشته LIFO) بردار؛ جدیدترین گره تولیدشده یعنی عمیق‌ترین
#          گره بسط‌نیافته انتخاب می‌شود
#        - اگر قبلاً در ES (گره‌های مشاهده‌شده) بود، نادیده بگیر
#        - گره را به ES اضافه کن
#        - پسین‌ها را بر اساس وضعیت چراغ خانه جاری بساز
#        - آزمون هدف پس از تولید هر گره انجام می‌شود (نکته ۲ جلسه)
#        - اگر پسین به هدف رسید (همه چراغ‌ها روشن) مسیر را با parent برگردان
#        - اگر پسین در ES نبود، آن را با پیوند والد به f اضافه کن
#   3- اگر f خالی شد و هدف نیافتیم، شکست
#
# نکته: چون مرز، پشته LIFO است، همیشه عمیق‌ترین گره بسط‌نیافته انتخاب
#       می‌شود ⇒ جستجوی عمقی
# -----------------------------------------------------------------------------
def dfs_light_switch(environment, initial_position):
    root = Node(initial_position, environment)   # حالت اولیه: همه چراغ‌ها خاموش
    frontier = [root]                            # مرز = پشته LIFO ⇒ جستجوی عمقی
    ES = []                                      # ES: مجموعه گره‌های مشاهده‌شده

    # آمار برای گزارش کارایی
    stats = {"expanded": 0, "generated": 0, "max_frontier": 1, "visited": 0}
    solution = []

    while frontier:
        # نمایش مرز در ابتدای هر تکرار (مانند جلسه پنجم)
        print("مرز (f):", [(n.position, n.state) for n in frontier])

        current_node = frontier.pop()            # انتخاب بر اساس LIFO
        state_key = [current_node.position, current_node.state]
        print("ES =", ES)

        if state_key in ES:
            # گره‌ای که یک‌بار بسط شده دوباره بررسی نمی‌شود (جلوگیری از حلقه)
            print(f"  گره {state_key} قبلاً در ES دیده شده → نادیده گرفته شد.")
        else:
            ES.append(state_key)
            stats["expanded"] += 1
            print(f"  گره {state_key} به ES اضافه شد.")

            # تولید پسین‌ها بر اساس وضعیت چراغ خانه جاری
            successors = generate_successors(current_node)
            print(f"  تعداد پسین‌ها: {len(successors)}")
            for s in successors:
                print("   ", s.action, "→", (s.position, s.state))

            for successor in successors:
                stats["generated"] += 1
                successor.num_node = stats["generated"]

                # آزمون هدف پس از تولید گره (نکته ۲ جلسه پنجم)
                if is_goal(successor.state):
                    print("  *** عامل به هدف رسید (همه چراغ‌ها روشن شدند) ***")
                    stats["visited"] = len(ES)
                    stats["max_frontier"] = max(stats["max_frontier"], len(frontier))
                    solution = extract_solution(successor, solution)
                    return solution, stats

                # حالت تکراری را به مرز اضافه نکن
                if [successor.position, successor.state] not in ES:
                    frontier.append(successor)

        stats["max_frontier"] = max(stats["max_frontier"], len(frontier))
        print("پایان یک تکرار -------------------------------------------")

    stats["visited"] = len(ES)
    return None, stats                           # شکست: جوابی وجود ندارد


# -----------------------------------------------------------------------------
# استخراج جواب: پیمایش پیوندهای parent از گره هدف تا ریشه
# خروجی هر گام: (اقدام، موضع عامل، وضعیت چراغ‌ها)
# -----------------------------------------------------------------------------
def extract_solution(node, solution):
    path = []
    while node is not None:
        path.append(node)
        node = node.parent
    path.reverse()
    for n in path:
        solution.append((n.action, n.position, n.state))
    return solution


# -----------------------------------------------------------------------------
# نمایش وضعیت چراغ‌ها: ● = روشن، ○ = خاموش
# -----------------------------------------------------------------------------
def print_board(state, position=None):
    for r in range(N):
        row = []
        for c in range(N):
            row.append("●" if state[r * N + c] else "○")
        print("  " + " ".join(row))
    if position is not None:
        print(f"  موضع عامل: خانه {position} (ردیف {position // N}، ستون {position % N})")


# -----------------------------------------------------------------------------
# نمایش فشرده چراغ‌ها در یک خط: مثال "1 0 0 | 0 1 0 | 0 0 0"
# -----------------------------------------------------------------------------
def lights_to_str(state):
    rows = []
    for r in range(N):
        rows.append(" ".join(str(state[r * N + c]) for c in range(N)))
    return " | ".join(rows)


# -----------------------------------------------------------------------------
# برنامه اصلی
# -----------------------------------------------------------------------------
if __name__ == "__main__":
    environment = (0,) * NUM_CELLS      # حالت اولیه: همه چراغ‌ها خاموش‌اند
    initial_position = 0                # عامل از خانه ۰ (بالا-چپ) شروع می‌کند

    print("=" * 60)
    print("مسئله روشنایی (عامل سوئیچ نور) در محیط ۳×۳ - جستجوی عمقی (DFS)")
    print("=" * 60)
    print("وضعیت اولیه محیط (همه چراغ‌ها خاموش):")
    print_board(environment, initial_position)
    print("-" * 60)

    solution, stats = dfs_light_switch(environment, initial_position)

    if solution is None:
        print("جوابی پیدا نشد!")
    else:
        print("=" * 60)
        print("جواب مسئله با جستجوی عمقی (DFS)")
        print("=" * 60)
        print(f"تعداد گام‌های مسیر جواب : {len(solution) - 1}")
        print(f"گره‌های بسط‌داده‌شده     : {stats['expanded']}")
        print(f"گره‌های تولیدشده        : {stats['generated']}")
        print(f"بیشینه اندازه مرز       : {stats['max_frontier']}")
        print(f"گره‌های بازدیدشده (ES)  : {stats['visited']}")

        print("-" * 60)
        print("مسیر جواب (گام‌به‌گام):")
        for i, (action, pos, state) in enumerate(solution):
            act = "شروع" if action is None else action
            print(f"  گام {i:2d} | اقدام: {act:10s} | موضع: {pos} | چراغ‌ها: {lights_to_str(state)}")

        print("-" * 60)
        print("وضعیت نهایی محیط (همه چراغ‌ها روشن):")
        print_board(solution[-1][2], solution[-1][1])
