from django.shortcuts import get_object_or_404, redirect, render
from django.contrib.auth import login, authenticate, logout
from django.contrib import messages
from django.db.models import Q
from django.core.paginator import Paginator
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import AppointmentBookingForm, CustomLoginForm, CustomUserRegistrationForm, RoomForm, RoommatePostForm, ReviewForm, UserProfileForm, QuizForm
from .models import Appointment, Notification, Review, Room, RoomImage, RoommatePost, SavedRoom, User, CompatibilityQuiz

def home(request):
    rooms_list = Room.objects.filter(status='available').select_related('owner').prefetch_related('images')

    # ── Get filter params ────────────────────────────────────────────
    query      = request.GET.get('q', '').strip()
    district   = request.GET.get('district', '').strip()
    price_min  = request.GET.get('price_min', '').strip()
    price_max  = request.GET.get('price_max', '').strip()
    area_min   = request.GET.get('area_min', '').strip()
    area_max   = request.GET.get('area_max', '').strip()
    has_wifi   = request.GET.get('wifi') == '1'
    has_ac     = request.GET.get('ac') == '1'
    has_parking = request.GET.get('parking') == '1'
    sort_by    = request.GET.get('sort', 'newest')

    # ── Apply filters ────────────────────────────────────────────────
    if query:
        rooms_list = rooms_list.filter(Q(title__icontains=query) | Q(address__icontains=query) | Q(description__icontains=query))

    if district:
        rooms_list = rooms_list.filter(address__icontains=district)

    if price_min:
        try:
            rooms_list = rooms_list.filter(price__gte=float(price_min) * 1_000_000)
        except ValueError:
            pass

    if price_max:
        try:
            rooms_list = rooms_list.filter(price__lte=float(price_max) * 1_000_000)
        except ValueError:
            pass

    if area_min:
        try:
            rooms_list = rooms_list.filter(area__gte=float(area_min))
        except ValueError:
            pass

    if area_max:
        try:
            rooms_list = rooms_list.filter(area__lte=float(area_max))
        except ValueError:
            pass

    if has_wifi:
        rooms_list = rooms_list.filter(has_wifi=True)
    if has_ac:
        rooms_list = rooms_list.filter(has_ac=True)
    if has_parking:
        rooms_list = rooms_list.filter(has_parking=True)

    # ── Sort ─────────────────────────────────────────────────────────
    sort_mapping = {
        'newest':     '-created_at',
        'price_asc':  'price',
        'price_desc': '-price',
        'area_asc':   'area',
        'area_desc':  '-area',
    }
    rooms_list = rooms_list.order_by(sort_mapping.get(sort_by, '-created_at'))

    # ── Pagination ───────────────────────────────────────────────────
    paginator   = Paginator(rooms_list, 6)
    page_number = request.GET.get('page')
    rooms       = paginator.get_page(page_number)

    query_params = request.GET.copy()
    query_params.pop('page', None)

    # Count active filters (for badge)
    active_filter_list = [
        bool(query), bool(district),
        bool(price_min), bool(price_max),
        bool(area_min), bool(area_max),
        has_wifi, has_ac, has_parking,
        sort_by != 'newest',
    ]
    active_filters = any(active_filter_list)
    filter_count   = sum(1 for f in active_filter_list if f)

    context = {
        'rooms':        rooms,
        'active_filters': active_filters,
        'filter_count': filter_count,
        'query_params': query_params.urlencode(),
        'sort_by':      sort_by,
        # Pass back current filter values for pre-filling
        'f_query':      query,
        'f_district':   district,
        'f_price_min':  price_min,
        'f_price_max':  price_max,
        'f_area_min':   area_min,
        'f_area_max':   area_max,
        'f_wifi':       has_wifi,
        'f_ac':         has_ac,
        'f_parking':    has_parking,
    }
    return render(request, 'core/home.html', context)



def register_view(request):
    if request.method == 'POST':
        form = CustomUserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Đăng ký tài khoản thành công!')
            return redirect('core:home')
    else:
        form = CustomUserRegistrationForm()
    return render(request, 'core/register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form  = CustomLoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'Chào mừng trở lại, {username}!')
                return redirect('core:home')
    else:
        form = CustomLoginForm()
        for field in form.fields.values():
            field.widget.attrs.update({'class': 'input input-bordered w-full'})
            
    return render(request, 'core/login.html', {'form': form})

def logout_view(request):
    logout(request)
    messages.info(request, 'Bạn đã đăng xuất thành công.')
    return redirect('core:home')
def room_detail(request, id):
    room = get_object_or_404(Room, id=id)
    is_saved = False
    
    if request.user.is_authenticated:
        is_saved = SavedRoom.objects.filter(user=request.user, room=room).exists()

    if request.method == 'POST':
        if not request.user.is_authenticated:
            messages.error(request, 'Bạn cần đăng nhập để gửi đánh giá!')
            return redirect('core:login')
            
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.user = request.user
            review.room = room
            review.save()
            messages.success(request, 'Cảm ơn bạn đã gửi đánh giá!')
            return redirect('core:room_detail', id=room.id)
    else:
        form = ReviewForm()

    appointment_form = AppointmentBookingForm()

    reviews = room.reviews.all().order_by('-created_at')

    context = {
        'room': room, 
        'is_saved': is_saved,
        'form': form,
        'reviews': reviews,
        'appointment_form': appointment_form,
    }
    return render(request, 'core/room_detail.html', context)


@login_required(login_url='core:login')
@require_POST
def create_appointment(request, id):
    room = get_object_or_404(Room, id=id)

    if request.user.role != 'seeker':
        messages.error(request, 'Chỉ người thuê mới có thể đặt lịch xem phòng.')
        return redirect('core:room_detail', id=room.id)

    if room.owner_id == request.user.id:
        messages.error(request, 'Bạn không thể đặt lịch cho phòng của chính mình.')
        return redirect('core:room_detail', id=room.id)

    if room.status != 'available':
        messages.error(request, 'Phòng này hiện không còn trống để đặt lịch xem.')
        return redirect('core:room_detail', id=room.id)

    form = AppointmentBookingForm(request.POST)
    if not form.is_valid():
        first_error = next(iter(form.errors.values()))[0]
        messages.error(request, first_error)
        return redirect('core:room_detail', id=room.id)

    scheduled_at = form.cleaned_data['scheduled_at']
    is_conflicted = Appointment.objects.filter(
        room=room,
        scheduled_at=scheduled_at,
        status__in=['pending', 'confirmed'],
    ).exists()
    if is_conflicted:
        messages.error(request, 'Khung giờ này đã có lịch hẹn. Vui lòng chọn thời gian khác.')
        return redirect('core:room_detail', id=room.id)

    appointment = form.save(commit=False)
    appointment.room = room
    appointment.seeker = request.user
    appointment.save()

    messages.success(request, 'Đặt lịch xem phòng thành công! Chủ trọ sẽ xác nhận sớm.')
    return redirect('core:room_detail', id=room.id)


@login_required(login_url='core:login')
def manage_appointments(request):
    if request.user.role != 'landlord':
        messages.error(request, 'Chỉ chủ trọ mới có quyền truy cập trang này.')
        return redirect('core:home')

    appointments = Appointment.objects.filter(room__owner=request.user).select_related('room', 'seeker').order_by('-scheduled_at')
    return render(request, 'core/manage_appointments.html', {'appointments': appointments, 'now': timezone.now()})


@login_required(login_url='core:login')
@require_POST
def update_appointment_status(request, id):
    appointment = get_object_or_404(Appointment, id=id, room__owner=request.user)
    old_status = appointment.status
    new_status = request.POST.get('status')
    allowed_statuses = {'confirmed', 'cancelled', 'done'}

    if new_status not in allowed_statuses:
        messages.error(request, 'Trạng thái lịch hẹn không hợp lệ.')
        return redirect('core:manage_appointments')

    appointment.status = new_status
    appointment.save(update_fields=['status'])

    status_text = dict(Appointment.STATUS_CHOICES).get(new_status, new_status)
    if old_status != new_status:
        Notification.objects.create(
            user=appointment.seeker,
            appointment=appointment,
            title='Cập nhật lịch hẹn xem phòng',
            message=f'Lịch hẹn phòng "{appointment.room.title}" đã được cập nhật: {status_text}.',
        )
    messages.success(request, f'Đã cập nhật lịch hẹn thành: {status_text}.')
    return redirect('core:manage_appointments')


@login_required(login_url='core:login')
def my_appointments(request):
    if request.user.role != 'seeker':
        messages.error(request, 'Chỉ người thuê mới có quyền truy cập trang này.')
        return redirect('core:home')

    appointments = Appointment.objects.filter(seeker=request.user).select_related('room', 'room__owner').order_by('-scheduled_at')
    return render(request, 'core/my_appointments.html', {'appointments': appointments, 'now': timezone.now()})


@login_required(login_url='core:login')
@require_POST
def cancel_my_appointment(request, id):
    appointment = get_object_or_404(Appointment, id=id, seeker=request.user)

    if appointment.status in ['cancelled', 'done']:
        messages.info(request, 'Lịch hẹn này không thể hủy thêm.')
        return redirect('core:my_appointments')

    appointment.status = 'cancelled'
    appointment.save(update_fields=['status'])
    messages.success(request, 'Bạn đã hủy lịch hẹn thành công.')
    return redirect('core:my_appointments')


@login_required(login_url='core:login')
def notifications_view(request):
    notifications = Notification.objects.filter(user=request.user)
    return render(request, 'core/notifications.html', {'notifications': notifications})


@login_required(login_url='core:login')
@require_POST
def mark_notification_read(request, id):
    notification = get_object_or_404(Notification, id=id, user=request.user)
    if not notification.is_read:
        notification.is_read = True
        notification.save(update_fields=['is_read'])

    if notification.appointment_id:
        return redirect('core:my_appointments')
    return redirect('core:notifications')


@login_required(login_url='core:login')
@require_POST
def mark_all_notifications_read(request):
    Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
    return redirect('core:notifications')
def roommate_list(request):
    post_list = RoommatePost.objects.filter(is_active=True)

    # Lấy các tham số filter từ GET
    query = request.GET.get('q', '').strip()
    target_area = request.GET.get('target_area', '').strip()
    budget_max = request.GET.get('budget_max', '').strip()
    pref_gender = request.GET.get('pref_gender', '')
    pref_smoking = request.GET.get('pref_smoking', '')

    # Apply filters
    if query:
        post_list = post_list.filter(
            Q(title__icontains=query) | 
            Q(description__icontains=query) |
            Q(target_area__icontains=query)
        )
    if target_area:
        post_list = post_list.filter(target_area__icontains=target_area)
    if budget_max:
        try:
            # Ngân sách (có thể nhập triệu đồng -> convert ra VNĐ)
            # Người dùng sẽ nhập kiểu 3000000 hoặc 3 (nếu ở template có JS xử lý).
            # Ở đây ta giả sử template truyền số VNĐ trực tiếp.
            b_max = float(budget_max)
            post_list = post_list.filter(budget__lte=b_max)
        except ValueError:
            pass
    if pref_gender in ['M', 'F', 'A']:
        post_list = post_list.filter(pref_gender=pref_gender)
    if pref_smoking in ['True', 'False', '1', '0']:
        smoking_val = True if pref_smoking in ['True', '1'] else False
        post_list = post_list.filter(pref_smoking=smoking_val)

    post_list = post_list.order_by('-created_at')

    active_filters = any([query, target_area, budget_max, pref_gender, pref_smoking])
    
    # Calculate compatibility if user is authenticated and has a quiz
    user_quiz = None
    if request.user.is_authenticated:
        try:
            user_quiz = request.user.quiz
        except CompatibilityQuiz.DoesNotExist:
            pass

    if user_quiz:
        # We need to evaluate the queryset to annotate scores since it's a python method
        posts_with_scores = []
        for i, post in enumerate(post_list):
            score = None
            try:
                author_quiz = post.author.quiz
                score = user_quiz.score_with(author_quiz)
            except CompatibilityQuiz.DoesNotExist:
                pass
            posts_with_scores.append({'post': post, 'score': score, 'original_index': i})
        
        # Sort by score (descending), then by date (original order, ascending index).
        # We use reverse=True, so higher score is better. For equal scores, we want smaller original_index,
        # so we negate it.
        posts_with_scores.sort(key=lambda x: (x['score'] if x['score'] is not None else -1, -x['original_index']), reverse=True)
        # Reconstruct list for paginator
        post_list = posts_with_scores
    else:
        # Wrap in dict for template consistency
        post_list = [{'post': post, 'score': None} for post in post_list]

    paginator = Paginator(post_list, 6) 
    page_number = request.GET.get('page') 
    posts = paginator.get_page(page_number) 
    
    # Prepare query params for pagination links
    query_params = request.GET.copy()
    if 'page' in query_params:
        del query_params['page']
        
    filter_count = sum(1 for x in [query, target_area, budget_max, pref_gender, pref_smoking] if x)

    context = {
        'posts': posts, 
        'has_quiz': user_quiz is not None,
        'f_query': query,
        'f_target_area': target_area,
        'f_budget_max': budget_max,
        'f_pref_gender': pref_gender,
        'f_pref_smoking': pref_smoking,
        'active_filters': active_filters,
        'filter_count': filter_count,
        'query_params': query_params.urlencode()
    }
    return render(request, 'core/roommate_list.html', context)
@login_required(login_url='core:login')
def create_room(request):
    if request.user.role != 'landlord':
        messages.error(request, 'Chỉ Chủ trọ mới có quyền đăng phòng!')
        return redirect('core:home')

    if request.method == 'POST':
        form = RoomForm(request.POST, request.FILES)
        if form.is_valid():
            room = form.save(commit=False)
            room.owner = request.user 
            room.save()
            images = request.FILES.getlist('images')
            for image in images:
                RoomImage.objects.create(room=room, image=image)

            messages.success(request, 'Đăng phòng trọ thành công! Đang chờ admin duyệt.')
            return redirect('core:room_detail', id=room.id)
    else:
        form = RoomForm()

    return render(request, 'core/create_room.html', {'form': form})
@login_required(login_url='core:login')
def create_roommate_post(request):
    if request.method == 'POST':
        form = RoommatePostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user 
            post.save()
            messages.success(request, 'Đăng tin tìm bạn ở ghép thành công!')
            return redirect('core:roommate_list') 
    else:
        form = RoommatePostForm()

    return render(request, 'core/create_roommate_post.html', {'form': form})
@login_required(login_url='core:login')
def profile_view(request):
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Cập nhật hồ sơ thành công!')
            return redirect('core:profile')
    else:
        form = UserProfileForm(instance=request.user)

    return render(request, 'core/profile.html', {'form': form})
@login_required(login_url='core:login')
def manage_rooms(request):
    if request.user.role != 'landlord':
        messages.error(request, 'Chỉ chủ trọ mới có quyền truy cập trang quản lý.')
        return redirect('core:home')
    my_rooms = Room.objects.filter(owner=request.user).order_by('-created_at')
    return render(request, 'core/manage_rooms.html', {'rooms': my_rooms})

@login_required(login_url='core:login')
@require_POST
def delete_room(request, id):
    room = get_object_or_404(Room, id=id, owner=request.user)
    room.delete()
    messages.success(request, f'Đã xóa phòng "{room.title}" thành công.')
    return redirect('core:manage_rooms')


@login_required(login_url='core:login')
@require_POST
def toggle_room_status(request, id):
    room = get_object_or_404(Room, id=id, owner=request.user)
    
    if room.status == 'available':
        room.status = 'rented'
        messages.info(request, f'Phòng "{room.title}" đã chuyển thành ĐÃ CHO THUÊ.')
    elif room.status == 'rented':
        room.status = 'available'
        messages.success(request, f'Phòng "{room.title}" đã chuyển thành CÒN TRỐNG.')
        
    room.save()
    return redirect('core:manage_rooms')
@login_required(login_url='core:login')
def dashboard_view(request):
    if not request.user.is_superuser and request.user.role != 'admin':
        messages.error(request, 'Khu vực cấm! Chỉ Quản trị viên mới có quyền truy cập.')
        return redirect('core:home')
    total_users = User.objects.count()
    total_landlords = User.objects.filter(role='landlord').count()
    total_seekers = User.objects.filter(role='seeker').count()
    total_rooms = Room.objects.count()
    available_rooms = Room.objects.filter(status='available').count()
    rented_rooms = Room.objects.filter(status='rented').count()
    total_posts = RoommatePost.objects.count()
    total_reviews = Review.objects.count()

    context = {
        'total_users': total_users,
        'total_landlords': total_landlords,
        'total_seekers': total_seekers,
        'total_rooms': total_rooms,
        'available_rooms': available_rooms,
        'rented_rooms': rented_rooms,
        'total_posts': total_posts,
        'total_reviews': total_reviews,
    }
    return render(request, 'core/dashboard.html', context)
def roommate_detail(request, id):
    post = get_object_or_404(RoommatePost, id=id)
    score = None
    
    if request.user.is_authenticated:
        try:
            user_quiz = request.user.quiz
            author_quiz = post.author.quiz
            score = user_quiz.score_with(author_quiz)
        except CompatibilityQuiz.DoesNotExist:
            pass
            
    return render(request, 'core/roommate_detail.html', {'post': post, 'score': score})
@require_POST
def toggle_save_room(request, id):
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Bạn cần đăng nhập để lưu phòng!'}, status=401)
        
    room = get_object_or_404(Room, id=id)
    saved_item = SavedRoom.objects.filter(user=request.user, room=room).first()
    
    if saved_item:
        saved_item.delete()
        is_saved = False
    else:
        SavedRoom.objects.create(user=request.user, room=room)
        is_saved = True
    return JsonResponse({'is_saved': is_saved})
@login_required(login_url='core:login')
def saved_rooms_view(request):
    saved_items = SavedRoom.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'core/saved_rooms.html', {'saved_items': saved_items})
@login_required(login_url='core:login')
def manage_roommate_posts(request):
    if request.user.role != 'seeker':
        messages.error(request, 'Chỉ Người thuê mới có quyền truy cập trang này.')
        return redirect('core:home')
    

    my_posts = RoommatePost.objects.filter(author=request.user).order_by('-created_at')
    return render(request, 'core/manage_roommate_posts.html', {'posts': my_posts})

@login_required(login_url='core:login')
@require_POST
def delete_roommate_post(request, id):
    post = get_object_or_404(RoommatePost, id=id, author=request.user)
    post.delete()
    messages.success(request, 'Đã xóa bài đăng thành công.')
    return redirect('core:manage_roommate_posts')

@login_required(login_url='core:login')
@require_POST
def toggle_roommate_post_status(request, id):
    post = get_object_or_404(RoommatePost, id=id, author=request.user)
    post.is_active = not post.is_active
    post.save()
    
    status_text = "HIỂN THỊ" if post.is_active else "ĐÃ ẨN"
    messages.success(request, f'Bài đăng đã chuyển thành {status_text}.')
    return redirect('core:manage_roommate_posts')

@login_required(login_url='core:login')
def edit_room(request, id):
    room = get_object_or_404(Room, id=id, owner=request.user)
    
    if request.method == 'POST':
        form = RoomForm(request.POST, request.FILES, instance=room)
        if form.is_valid():
            form.save()
            
            # Handle new images
            images = request.FILES.getlist('images')
            for image in images:
                RoomImage.objects.create(room=room, image=image)
                
            messages.success(request, f'Đã cập nhật phòng "{room.title}" thành công!')
            return redirect('core:manage_rooms')
    else:
        form = RoomForm(instance=room)

    return render(request, 'core/edit_room.html', {'form': form, 'room': room})

@login_required(login_url='core:login')
def edit_roommate_post(request, id):
    post = get_object_or_404(RoommatePost, id=id, author=request.user)
    
    if request.method == 'POST':
        form = RoommatePostForm(request.POST, instance=post)
        if form.is_valid():
            form.save()
            messages.success(request, 'Đã cập nhật bài đăng thành công!')
            return redirect('core:manage_roommate_posts')
    else:
        form = RoommatePostForm(instance=post)

    return render(request, 'core/edit_roommate_post.html', {'form': form, 'post': post})

@login_required(login_url='core:login')
def update_quiz(request):
    try:
        quiz = request.user.quiz
    except CompatibilityQuiz.DoesNotExist:
        quiz = CompatibilityQuiz(user=request.user)

    if request.method == 'POST':
        form = QuizForm(request.POST, instance=quiz)
        if form.is_valid():
            form.save()
            messages.success(request, 'Cập nhật trắc nghiệm lối sống thành công!')
            return redirect('core:profile')
    else:
        form = QuizForm(instance=quiz)

    return render(request, 'core/quiz.html', {
        'form': form,
        'questions': CompatibilityQuiz.QUESTIONS,
    })