"""Bảng thi đua tài xế - viết đơn giản cho người mới học.
Tự cài đặt thuật toán Merge Sort ổn định, không dùng sorted(), sort(), lambda hay thư viện ngoài.
"""


def la_diem_hop_le(rating):
    """Điểm phải là số nguyên hoặc số thực từ 0 đến 5 (không nhận True/False)."""
    la_so = type(rating) == int or type(rating) == float
    return la_so and 0 <= rating <= 5


def la_so_chuyen_hop_le(trips):
    """Số chuyến phải là số nguyên không âm (không nhận True/False)."""
    return type(trips) == int and trips >= 0


def chuan_hoa_quy_tac(rule):
    """Bỏ khoảng trắng hai đầu và chuyển về chữ thường."""
    if type(rule) == str:
        rule_clean = rule.strip()
    else:
        rule_clean = str(rule)
    rule_norm = rule_clean.lower()
    return rule_clean, rule_norm


def dung_truoc_thi_dua(a, b):
    """So sánh theo quy tắc 'thi đua': điểm giảm dần -> số chuyến giảm dần -> mã tăng dần.
    Dùng <= ở tiêu chí cuối để giữ tính ổn định cho Merge Sort.
    """
    if a[3] != b[3]:
        return a[3] > b[3]
    if a[2] != b[2]:
        return a[2] > b[2]
    return a[0] <= b[0]


def dung_truoc_theo_ma(a, b):
    """So sánh theo mã tài xế tăng dần (ổn định)."""
    return a[0] <= b[0]


def dung_truoc_theo_ten_giam(a, b):
    """So sánh theo tên tài xế giảm dần (ổn định: bằng tên vẫn giữ phần tử bên trái)."""
    return a[1] >= b[1]


def merge(left, right, ham_so_sanh):
    """Trộn 2 danh sách đã sắp xếp thành 1 danh sách đã sắp xếp."""
    result = []
    i = 0
    j = 0

    while i < len(left) and j < len(right):
        if ham_so_sanh(left[i], right[j]):
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    while i < len(left):
        result.append(left[i])
        i += 1
    while j < len(right):
        result.append(right[j])
        j += 1

    return result


def merge_sort(ds, ham_so_sanh):
    """Thuật toán sắp xếp trộn (Merge Sort) tự cài đặt, không sửa danh sách gốc."""
    if len(ds) <= 1:
        ban_sao = []
        for item in ds:
            ban_sao.append(item)
        return ban_sao

    mid = len(ds) // 2
    left = merge_sort(ds[:mid], ham_so_sanh)
    right = merge_sort(ds[mid:], ham_so_sanh)
    return merge(left, right, ham_so_sanh)


def valid_drivers(drivers):
    """Tách danh sách tài xế thành 2 list: (tài xế hợp lệ, thông báo bỏ qua)."""
    good = []
    skipped = []

    for driver in drivers:
        code = driver[0]
        trips = driver[2]
        rating = driver[3]

        if not la_diem_hop_le(rating):
            skipped.append("Bỏ qua " + str(code) + ": điểm " + str(rating))
        elif not la_so_chuyen_hop_le(trips):
            skipped.append("Bỏ qua " + str(code) + ": số chuyến " + str(trips))
        else:
            good.append(driver)

    return good, skipped


def sap_xep_tai_xe(good, rule_norm):
    """Sắp xếp danh sách tài xế hợp lệ bằng Merge Sort tự viết."""
    if rule_norm == "thi đua":
        return merge_sort(good, dung_truoc_thi_dua)
    luot_1 = merge_sort(good, dung_truoc_theo_ma)
    luot_2 = merge_sort(luot_1, dung_truoc_theo_ten_giam)
    return luot_2


def rank_drivers(drivers, rule):
    """Trả về list mã tài xế đã xếp theo quy tắc ('thi đua' hoặc 'danh bạ')."""
    rule_clean, rule_norm = chuan_hoa_quy_tac(rule)
    if rule_norm != "thi đua" and rule_norm != "danh bạ":
        raise ValueError("Quy tắc không hợp lệ: " + rule_clean)

    good, _ = valid_drivers(drivers)
    ranked = sap_xep_tai_xe(good, rule_norm)

    codes = []
    for driver in ranked:
        codes.append(driver[0])
    return codes


def board(drivers, rule, k):
    """Trả về tối đa k dòng bảng xếp hạng và nối thêm các dòng tài xế bị bỏ qua."""
    rule_clean, rule_norm = chuan_hoa_quy_tac(rule)
    if rule_norm != "thi đua" and rule_norm != "danh bạ":
        return ["Quy tắc không hợp lệ: " + rule_clean]

    good, skipped = valid_drivers(drivers)
    ranked = sap_xep_tai_xe(good, rule_norm)

    lines = []
    if k > 0:
        so_dong = k
        if so_dong > len(ranked):
            so_dong = len(ranked)

        for i in range(so_dong):
            driver = ranked[i]
            code = driver[0]
            name = driver[1]
            trips = driver[2]
            rating = driver[3]
            thu_tu = i + 1
            dong = f"{thu_tu}. {code} {name} {rating} điểm, {trips} chuyến"
            lines.append(dong)

    for thong_bao in skipped:
        lines.append(thong_bao)

    return lines


if __name__ == "__main__":
    sample = [
        ("TX204", "Minh", 52, 4.8),
        ("TX117", "Khang", 61, 4.9),
        ("TX309", "Long", 48, 4.8),
        ("TX150", "Minh", 52, 4.8),
        ("TX221", "Tâm", 40, 4.6),
        ("TX098", "Hưng", 61, 4.9),
        ("TX999", "Phúc", 30, 5.5),
        ("TX888", "Quân", -2, 4.0),
    ]

    print("=== THI ĐUA ===")
    for line in board(sample, " THI ĐUA ", 6):
        print(line)

    print("=== DANH BẠ ===")
    print(rank_drivers(sample, "danh bạ"))