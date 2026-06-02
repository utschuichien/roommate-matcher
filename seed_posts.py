import os
import django
import random
from faker import Faker

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'RoommateMatcher.settings')
django.setup()

from core.models import User, RoommatePost

fake = Faker('vi_VN')

TARGET_AREAS = [
    "Khu vực Liên Chiểu (Gần ĐH Bách Khoa, Sư Phạm)",
    "Khu vực Hải Châu (Gần ĐH Duy Tân, Kiến Trúc, Đông Á)",
    "Khu vực Ngũ Hành Sơn (Gần ĐH Kinh Tế, CĐ Việt Hàn)",
    "Khu vực Thanh Khê (Gần CĐ Thương Mại, ĐH Thể Dục Thể Thao)",
    "Làng Đại Học Đà Nẵng (Khu vực Hòa Quý)",
    "Khu vực Cầu Rồng / Sơn Trà (Thuận tiện đi làm)"
]

# BỔ SUNG MẢNG BIẾN TẤU HÀNH ĐỘNG HÚT KHÁCH
POST_HOOKS = [
    "Cần tìm gấp", 
    "Tìm bạn share phòng trọ thiện chí", 
    "Tìm bạn cùng phòng sòng phẳng", 
    "Muốn ở ghép share chi phí quanh", 
    "Tìm người ở ghép căn hộ mini sạch sẽ"
]

DESCRIPTIONS = [
    "Mình học Bách Khoa năm 3, cần tìm 1 bạn nam ở ghép khu vực Liên Chiểu. Phòng đã có sẵn bếp và tủ lạnh, chỉ cần vào ở. Tính mình thoải mái, sạch sẽ.",
    "Tìm 1 bạn nữ ở ghép khu vực gần ĐH Kinh Tế. Căn hộ mini giá 2tr5 share đôi. Yêu cầu gọn gàng, sòng phẳng tiền bạc, ít dẫn bạn bè về phòng.",
    "Mình năm nhất ĐH Duy Tân, muốn tìm phòng hoặc bạn ở ghép khu vực Hải Châu hoặc Thanh Khê. Budget của mình tầm 1tr2 - 1tr5 quay đầu.",
    "Cần tìm người ở ghép gấp! Phòng rộng 30m2 ở kiệt đường Lê Duẩn, rất trung tâm. Giờ giấc tự do, chủ nhà thân thiện. Ưu tiên các bạn đã đi làm hoặc sinh viên năm cuối.",
    "Mình đang tìm một phòng trọ để ghép quanh khu vực Nam Kỳ Khởi Nghĩa. Mình đi thực tập cả ngày tối mới về nên chỉ cần chỗ ngủ sạch sẽ, có điều hòa."
]

def seed_roommate_posts():
    print("🧹 Đang dọn dẹp các bài tìm ở ghép cũ...")
    RoommatePost.objects.all().delete()

    print("🔍 Đang tìm kiếm Người thuê (seeker)...")
    seekers = list(User.objects.filter(role='seeker'))

    if not seekers:
        print("⚠️ Không tìm thấy Người thuê nào! Vui lòng chạy file seed_rooms.py trước.")
        return

    print("🙋 Đang tạo 20 Bài tìm bạn ở ghép tại Đà Nẵng...")
    for _ in range(20):
        area = random.choice(TARGET_AREAS)
        pref_gen = random.choice(['M', 'F', 'A'])
        
        gen_str = "Nam" if pref_gen == 'M' else "Nữ" if pref_gen == 'F' else "bạn cùng phòng"
        
        # TẠO TIÊU ĐỀ BIẾN TẤU THÔNG MINH
        area_clean = area.split('(')[0].strip()
        title = f"{random.choice(POST_HOOKS)} {gen_str} - {area_clean}"
        
        RoommatePost.objects.create(
            author=random.choice(seekers),
            title=title,
            description=random.choice(DESCRIPTIONS),
            target_area=area,
            budget=random.randint(10, 25) * 100000, 
            pref_gender=pref_gen,
            pref_smoking=random.choice([True, False]),
            is_active=True
        )

    print("✅ HOÀN TẤT! Đã tạo thành công 20 bài tìm bạn ở ghép đậm chất Đà Nẵng.")

if __name__ == '__main__':
    seed_roommate_posts()