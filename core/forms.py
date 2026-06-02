from django import forms
from django.utils import timezone
from django.contrib.auth.forms import UserCreationForm
from .models import Appointment, CompatibilityQuiz, User, Room, RoommatePost, Review
from django.contrib.auth.forms import AuthenticationForm


class MultipleFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True

class CustomUserRegistrationForm(UserCreationForm):
    # BƯỚC 1: Tự định nghĩa lại các lựa chọn Vai trò (Bỏ Admin đi)
    ALLOWED_ROLES = (
        ('landlord', 'Chủ trọ'),
        ('seeker', 'Người tìm phòng / Ở ghép'),
    )
    # Ghi đè trường role bằng danh sách lựa chọn mới
    role = forms.ChoiceField(choices=ALLOWED_ROLES, label='Bạn là ai?')

    class Meta:
        model = User
        fields = ('username', 'email', 'role', 'phone_number')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            # BƯỚC 2: Xóa toàn bộ các dòng chữ hướng dẫn (help_text) mặc định của Django
            field.help_text = '' 
            
            # Thêm class CSS của DaisyUI
            if field_name == 'role':
                field.widget.attrs.update({'class': 'select select-bordered w-full'})
            else:
                field.widget.attrs.update({'class': 'input input-bordered w-full'})
class RoomForm(forms.ModelForm):
    # Thêm trường tải ảnh (cho phép chọn nhiều file)
    images = forms.FileField(
        widget=MultipleFileInput(attrs={'multiple': True}), 
        required=False, 
        label="Hình ảnh phòng (Có thể chọn nhiều ảnh)"
    )

    class Meta:
        model = Room
        fields = ['title', 'description', 'price', 'area', 'address', 'has_wifi', 'has_ac', 'has_parking']
        labels = {
            'title': 'Tiêu đề bài đăng',
            'description': 'Mô tả chi tiết',
            'price': 'Giá thuê (VNĐ/tháng)',
            'area': 'Diện tích (m²)',
            'address': 'Địa chỉ chi tiết',
            'has_wifi': 'Có Wifi',
            'has_ac': 'Có Điều hòa',
            'has_parking': 'Có Chỗ để xe',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            # Add class DaisyUI cho các ô nhập liệu
            if field_name not in ['has_wifi', 'has_ac', 'has_parking', 'images']:
                field.widget.attrs.update({'class': 'input input-bordered w-full'})
            # Add class DaisyUI cho các ô checkbox (Tiện ích)
            elif field_name in ['has_wifi', 'has_ac', 'has_parking']:
                field.widget.attrs.update({'class': 'checkbox checkbox-primary'})
            # Add class DaisyUI cho nút chọn file
            elif field_name == 'images':
                field.widget.attrs.update({'class': 'file-input file-input-bordered file-input-primary w-full'})
class RoommatePostForm(forms.ModelForm):
    class Meta:
        model = RoommatePost
        fields = ['title', 'target_area', 'budget', 'pref_gender', 'pref_smoking', 'description']
        labels = {
            'title': 'Tiêu đề bài đăng (VD: Cần tìm nam ở ghép quận Cầu Giấy)',
            'target_area': 'Khu vực muốn tìm (Quận/Huyện, Tên đường)',
            'budget': 'Ngân sách tối đa (VNĐ/tháng)',
            'pref_gender': 'Giới tính mong muốn',
            'pref_smoking': 'Chấp nhận người hút thuốc?',
            'description': 'Mô tả thêm về bản thân và yêu cầu',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            if field_name == 'pref_smoking':
                # Checkbox dùng class riêng của DaisyUI
                field.widget.attrs.update({'class': 'toggle toggle-primary'})
            elif field_name == 'pref_gender':
                # Dropdown chọn giới tính
                field.widget.attrs.update({'class': 'select select-bordered w-full'})
            else:
                # Các ô nhập text thông thường
                field.widget.attrs.update({'class': 'input input-bordered w-full'})

class UserProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'phone_number', 'gender', 'is_smoking', 'avatar']
        labels = {
            'first_name': 'Tên',
            'last_name': 'Họ',
            'phone_number': 'Số điện thoại liên hệ',
            'gender': 'Giới tính',
            'is_smoking': 'Bạn có hút thuốc không?',
            'avatar': 'Ảnh đại diện (Avatar)',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            if field_name == 'is_smoking':
                field.widget.attrs.update({'class': 'toggle toggle-primary'})
            elif field_name == 'gender':
                field.widget.attrs.update({'class': 'select select-bordered w-full'})
            elif field_name == 'avatar':
                field.widget.attrs.update({'class': 'file-input file-input-bordered file-input-primary w-full'})
            else:
                field.widget.attrs.update({'class': 'input input-bordered w-full'})
class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['rating', 'comment']
        labels = {
            'rating': 'Đánh giá của bạn',
            'comment': 'Nội dung bình luận',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Sử dụng class của DaisyUI
        self.fields['rating'].widget.attrs.update({'class': 'select select-bordered w-full md:w-1/3'})
        self.fields['comment'].widget.attrs.update({
            'class': 'textarea textarea-bordered w-full', 
            'rows': 3, 
            'placeholder': 'Chia sẻ trải nghiệm của bạn về căn phòng này...'
        })

class CustomLoginForm(AuthenticationForm):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            for field_name, field in self.fields.items():
            # Tự động thêm class của DaisyUI vào tất cả các ô nhập liệu
                field.widget.attrs.update({
                'class': 'input input-bordered w-full',
                'placeholder': field.label  # Tùy chọn: Thêm placeholder cho đẹp
            })


class AppointmentBookingForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ['scheduled_at', 'note']
        labels = {
            'scheduled_at': 'Thời gian hẹn xem phòng',
            'note': 'Ghi chú cho chủ trọ',
        }
        widgets = {
            'scheduled_at': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['scheduled_at'].widget.attrs.update({'class': 'input input-bordered w-full'})
        self.fields['note'].widget.attrs.update({
            'class': 'textarea textarea-bordered w-full',
            'rows': 3,
            'placeholder': 'Ví dụ: Mình tới xem phòng sau giờ làm, khoảng 18:00',
        })

    def clean_scheduled_at(self):
        scheduled_at = self.cleaned_data['scheduled_at']
        if scheduled_at <= timezone.now():
            raise forms.ValidationError('Vui lòng chọn thời gian trong tương lai.')
        return scheduled_at


class QuizForm(forms.ModelForm):
    """Form làm quiz tương thích lifestyle."""

    class Meta:
        model = CompatibilityQuiz
        fields = [
            'sleep_time', 'cleanliness', 'noise_level', 'pet_friendly',
            'cooking', 'study_at_home', 'guests', 'gym', 'diet', 'personality',
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            field.required = False
            field.widget.attrs.update({'class': 'select select-bordered w-full'})
            field.empty_label = None
            # Add blank option
            field.widget = forms.Select(
                choices=[('', 'Chọn câu trả lời...')] + list(field.choices),
                attrs={'class': 'select select-bordered w-full'}
            )