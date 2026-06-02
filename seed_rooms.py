import os
import django
import random
import requests
from django.core.files.base import ContentFile
from faker import Faker

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'RoommateMatcher.settings')
django.setup()

from core.models import User, Room, RoomImage

fake = Faker('vi_VN')

DISTRICTS = [
    "Quận Liên Chiểu, TP. Đà Nẵng", 
    "Quận Hải Châu, TP. Đà Nẵng", 
    "Quận Ngũ Hành Sơn, TP. Đà Nẵng", 
    "Quận Thanh Khê, TP. Đà Nẵng",
    "Quận Sơn Trà, TP. Đà Nẵng",
    "Quận Cẩm Lệ, TP. Đà Nẵng"
]

STREETS = [
    "Tôn Đức Thắng", "Nguyễn Lương Bằng", "Âu Cơ", "Ngô Thì Nhậm",
    "Lê Duẩn", "Nguyễn Văn Linh", "Hoàng Diệu", "Núi Thành",
    "Điện Biên Phủ", "Nguyễn Hoàng", "Trần Cao Vân",
    "Lê Văn Hiến", "Châu Thị Tế", "Ngũ Hành Sơn", "Nam Kỳ Khởi Nghĩa"
]

# BỔ SUNG MẢNG TỪ KHÓA ĐỂ BIẾN TẤU TIÊU ĐỀ PHÒNG
ROOM_TYPES = [
    "Phòng trọ khép kín mới xây", 
    "Chung cư mini full nội thất", 
    "Phòng trọ giá rẻ cho sinh viên", 
    "Căn hộ Studio có ban công cực thoáng",
    "Phòng trọ ở kiệt rộng an ninh", 
    "Kí túc xá cao cấp đầy đủ tiện nghi"
]

ROOM_HIGHLIGHTS = [
    "giờ giấc tự do không chung chủ",
    "gần trạm xe buýt và chợ",
    "an ninh cực tốt có camera 24/7",
    "điện nước giá nhà nước",
    "phòng rộng rãi thoáng mát sạch sẽ"
]

REAL_ROOM_IMAGES = [
    "https://images.unsplash.com/photo-1522708323590-d24dbb6b0267?w=800&q=80",
    "https://images.unsplash.com/photo-1502672260266-1c1de2d966ce?w=800&q=80",
    "https://images.unsplash.com/photo-1560448204-e02f11c3d0e2?w=800&q=80",
    "https://images.unsplash.com/photo-1363624611640-ee7d3ca24d55?w=800&q=80",
    "https://images.unsplash.com/photo-1554995207-c18c203602cb?w=800&q=80",
    "https://images.unsplash.com/photo-1536376072261-38c75010e6c9?w=800&q=80",
    "https://images.unsplash.com/photo-1505691938895-1758d7feb511?w=800&q=80",
    "https://images.unsplash.com/photo-1598928506311-c55dd1b31412?w=800&q=80",
    "https://images.unsplash.com/photo-1497366216548-37526070297c?w=800&q=80",
    "https://images.unsplash.com/photo-1513694203232-719a280e022f?w=800&q=80"
]

def seed_data():
    print("🧹 Đang dọn dẹp dữ liệu cũ...")
    User.objects.exclude(is_superuser=True).delete()

    print("🧑‍🤝‍🧑 Đang tạo 20 Người dùng...")
    users = []
    for _ in range(20):
        user = User.objects.create_user(
            username=f"{fake.user_name()}_{_}",
            email=fake.email(),
            password='password123',
            role=random.choice(['landlord', 'seeker']),
            phone_number=fake.phone_number(),
            gender=random.choice(['M', 'F']),
            first_name=fake.first_name(),
            last_name=fake.last_name()
        )
        users.append(user)

    landlords = [u for u in users if u.role == 'landlord']
    if not landlords:
        admin_landlord = User.objects.create_user(
            username="chutro_danang", email="chutro@gmail.com", password="password123", role="landlord"
        )
        landlords.append(admin_landlord)

    print("🏠 Đang tạo 20 Phòng trọ khu vực Đà Nẵng...")
    for _ in range(20):
        street = random.choice(STREETS)
        district = random.choice(DISTRICTS)
        full_address = f"Số {random.randint(1, 200)} K{random.randint(10, 99)}/{random.randint(1, 50)} đường {street}, {district}"
        
        # TRỘN NGẪU NHIÊN TIÊU ĐỀ KHÁC NHAU
        title = f"{random.choice(ROOM_TYPES)} tại đường {street}, {random.choice(ROOM_HIGHLIGHTS)}"
        
        room = Room.objects.create(
            owner=random.choice(landlords),
            title=title,
            description=f"Phòng trọ sạch sẽ, kiệt ô tô vào được tại đường {street}. Gần chợ, khu an ninh, không lo ngập nước mùa mưa. Có sẵn điều hòa, nóng lạnh, giờ giấc tự do thoải mái.",
            price=random.randint(12, 45) * 100000, 
            area=random.randint(15, 35),
            address=full_address,
            has_wifi=random.choice([True, False]),
            has_ac=random.choice([True, False]),
            has_parking=random.choice([True, False]),
            status=random.choices(['available', 'rented'], weights=[85, 15])[0]
        )
        
        try:
            image_url = random.choice(REAL_ROOM_IMAGES)
            response = requests.get(image_url, timeout=5)
            
            if response.status_code == 200:
                room_image = RoomImage(room=room)
                file_name = f"room_{room.id}_cover.jpg"
                room_image.image.save(file_name, ContentFile(response.content), save=True)
                print(f" -> Đã lưu: {room.title[:40]}...")
        except Exception as e:
            print(f"  -> Bỏ qua ảnh của phòng {room.id}")

    print("✅ HOÀN TẤT! Đã có 20 phòng trọ tại Đà Nẵng.")

if __name__ == '__main__':
    seed_data()