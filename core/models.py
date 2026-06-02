from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    ROLE_CHOICES = (
        ('landlord', 'Chủ trọ'),
        ('seeker', 'Người thuê / Tìm bạn ở ghép'),
        ('admin', 'Quản trị viên'),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='seeker')
    phone_number = models.CharField(max_length=15, blank=True, null=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    gender = models.CharField(max_length=10, choices=[('M', 'Nam'), ('F', 'Nữ'), ('O', 'Khác')], blank=True)
    is_smoking = models.BooleanField(default=False)

class Room(models.Model):
    STATUS_CHOICES = (
        ('available', 'Còn trống'),
        ('rented', 'Đã cho thuê'),
        ('pending', 'Chờ duyệt'),
        ('rejected', 'Đã từ chối'),
    )
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='rooms')
    title = models.CharField(max_length=255)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2) 
    area = models.FloatField() 
    address = models.CharField(max_length=255)
    has_wifi = models.BooleanField(default=True)
    has_ac = models.BooleanField(default=False)
    has_parking = models.BooleanField(default=False)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

class RoomImage(models.Model):
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='room_images/')

class RoommatePost(models.Model):
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='roommate_posts')
    title = models.CharField(max_length=255)
    description = models.TextField()
    budget = models.DecimalField(max_digits=10, decimal_places=2) 
    target_area = models.CharField(max_length=255) 
    pref_gender = models.CharField(max_length=10, choices=[('M', 'Nam'), ('F', 'Nữ'), ('A', 'Bất kỳ')], default='A')
    pref_smoking = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

class Review(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name='reviews')
    rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)]) 
    comment = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
class SavedRoom(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='saved_rooms')
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name='saved_by_users')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        # Đảm bảo 1 user chỉ có thể lưu 1 phòng 1 lần (không bị lặp data)
        unique_together = ('user', 'room')

    def __str__(self):
        return f"{self.user.username} saved {self.room.title}"


class Appointment(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Chờ xác nhận'),
        ('confirmed', 'Đã xác nhận'),
        ('cancelled', 'Đã hủy'),
        ('done', 'Hoàn tất'),
    )

    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name='appointments')
    seeker = models.ForeignKey(User, on_delete=models.CASCADE, related_name='appointments')
    scheduled_at = models.DateTimeField()
    note = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-scheduled_at']

    def __str__(self):
        return f"{self.seeker.username} - {self.room.title} ({self.scheduled_at:%d/%m/%Y %H:%M})"


class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    appointment = models.ForeignKey(Appointment, on_delete=models.CASCADE, related_name='notifications', blank=True, null=True)
    title = models.CharField(max_length=255)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.title}"


class CompatibilityQuiz(models.Model):
    """Lưu câu trả lời quiz lifestyle của mỗi user."""

    # Giờ ngủ
    SLEEP_CHOICES = [(1, 'Trước 22h'), (2, '22h–24h'), (3, 'Sau nỮda đêm')]
    # Vệ sinh
    CLEAN_CHOICES = [(1, 'Rất gọn gàng'), (2, 'Bình thường'), (3, 'Thoải mái')]
    # Ồn ào
    NOISE_CHOICES = [(1, 'Thích yên tĩnh'), (2, 'Bình thường'), (3, 'Không ngại ồn')]
    # Thú cưng
    PET_CHOICES = [(1, 'Không thích'), (2, 'Không vấn đề'), (3, 'Rất thích')]
    # Nấu ăn
    COOK_CHOICES = [(1, 'Không bao giờ'), (2, 'Đôi khi'), (3, 'Thường xuyên')]
    # Học/làm tại phòng
    STUDY_CHOICES = [(1, 'Không'), (2, 'Đôi khi'), (3, 'Hầu như mọi ngày')]
    # Khách đến chơi
    GUEST_CHOICES = [(1, 'Không bao giờ'), (2, 'Đôi khi'), (3, 'Thường xuyên')]
    # Tập thể dục
    GYM_CHOICES = [(1, 'Không'), (2, 'Đôi khi'), (3, 'Hàng ngày')]
    # Ăn kiêng / chế độ ăn
    DIET_CHOICES = [(1, 'Không kiêng cữ'), (2, 'Hạn chế một số'), (3, 'Eatclean / Chay')]
    # Tính cách
    PERSONALITY_CHOICES = [(1, 'Hướng nội'), (2, 'Cân bằng'), (3, 'Hướng ngoại')]

    user          = models.OneToOneField(User, on_delete=models.CASCADE, related_name='quiz')
    sleep_time    = models.IntegerField(choices=SLEEP_CHOICES,       null=True, blank=True)
    cleanliness   = models.IntegerField(choices=CLEAN_CHOICES,       null=True, blank=True)
    noise_level   = models.IntegerField(choices=NOISE_CHOICES,       null=True, blank=True)
    pet_friendly  = models.IntegerField(choices=PET_CHOICES,         null=True, blank=True)
    cooking       = models.IntegerField(choices=COOK_CHOICES,        null=True, blank=True)
    study_at_home = models.IntegerField(choices=STUDY_CHOICES,       null=True, blank=True)
    guests        = models.IntegerField(choices=GUEST_CHOICES,       null=True, blank=True)
    gym           = models.IntegerField(choices=GYM_CHOICES,         null=True, blank=True)
    diet          = models.IntegerField(choices=DIET_CHOICES,        null=True, blank=True)
    personality   = models.IntegerField(choices=PERSONALITY_CHOICES, null=True, blank=True)
    updated_at    = models.DateTimeField(auto_now=True)

    QUESTIONS = [
        ('sleep_time',    'Giờ ngủ thường ngày của bạn?',         'bi-moon-stars',   SLEEP_CHOICES),
        ('cleanliness',   'Mức độ gọn gàng của bạn?',            'bi-stars',        CLEAN_CHOICES),
        ('noise_level',   'Bạn có ngại tiếng ồn không?',          'bi-volume-up',    NOISE_CHOICES),
        ('pet_friendly',  'Bạn có thích thú cưng không?',         'bi-emoji-heart-eyes', PET_CHOICES),
        ('cooking',       'Bạn nấu ăn trong phòng bao nhiêu?',     'bi-fire',         COOK_CHOICES),
        ('study_at_home', 'Bạn học / làm tại phòng bao nhiêu?', 'bi-laptop',       STUDY_CHOICES),
        ('guests',        'Bạn mời khách đến chơi bao nhiêu?',  'bi-people',       GUEST_CHOICES),
        ('gym',           'Bạn tập thể dục bao nhiêu?',           'bi-bicycle',      GYM_CHOICES),
        ('diet',          'Chế độ ăn uống của bạn?',              'bi-egg-fried',    DIET_CHOICES),
        ('personality',   'Tính cách của bạn?',                    'bi-person-circle', PERSONALITY_CHOICES),
    ]

    def answered_count(self):
        fields = [f[0] for f in self.QUESTIONS]
        return sum(1 for f in fields if getattr(self, f) is not None)

    def score_with(self, other):
        """Tính % tương thích giữa self và other (cả hai đều là CompatibilityQuiz)."""
        fields = [f[0] for f in self.QUESTIONS]
        total, matched = 0, 0
        for f in fields:
            a = getattr(self, f)
            b = getattr(other, f)
            if a is not None and b is not None:
                total += 1
                diff = abs(a - b)
                if diff == 0:
                    matched += 1
                elif diff == 1:
                    matched += 0.5
        return round((matched / total) * 100) if total else None

    def __str__(self):
        return f"Quiz của {self.user.username}"