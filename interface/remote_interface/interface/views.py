from django.shortcuts import render, redirect
from django.http import HttpResponse, JsonResponse
from django.template import loader
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.core.files.base import ContentFile
import base64
import uuid
import json
from .models import Collection, Annotation, Robot
from datetime import datetime

CAMERA_FEEDS = {}

# Login view
@csrf_exempt
def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            # Redirect to the page user was trying to access or to index
            next_url = request.GET.get('next', 'home')
            return redirect(next_url)
        else:
            # Return login page with error message
            template = loader.get_template("interface/login.html")
            return HttpResponse(template.render({'error': 'Invalid credentials'}, request))
    else:
        template = loader.get_template("interface/login.html")
        return HttpResponse(template.render({}, request))

# Logout view
def logout_view(request):
    logout(request)
    return redirect('login')

# Apply login_required decorator to all views that need authentication
@login_required(login_url='login')
def index(request):
    api_key = request.GET.get('robot_id')
    robot = Robot.objects.get(api_key=api_key)
    template = loader.get_template("interface/index.html")
    data = {
        "robot": {
            "active": robot.active,
            "name": robot.name,
            "api_key": robot.api_key
        }
    }
    return HttpResponse(template.render(data, request))

@csrf_exempt
def log_recieve(request):
    if request.method == 'POST':
        print(request.body)
        data = json.loads(request.body)
        type = data.get('type')
        api_key = data.get('api_key')
        robot = Robot.objects.get(api_key=api_key)
        print(type)
        if type == 'litter_collection':
            try:
                # Get data from POST request
                class_label = data.get('class_label')
                image_base64 = data.get('image')
                
                if image_base64 is not None:
                    print("image is not None")

                    # Create new Collection object
                    collection = Collection(
                        class_label=class_label,
                        robot=robot
                    )


                    format, imgstr = image_base64.split(';base64,') if ';base64,' in image_base64 else ('', image_base64)
                    ext = format.split('/')[-1] if '/' in format else 'jpg'
                    image_data = base64.b64decode(imgstr)
                    
                    # Create a temporary file
                    image_file = ContentFile(image_data, name=f"{uuid.uuid4()}.{ext}")
                    
                    # Assign to model field
                    collection.image = image_file

                    collection.save()
                else:
                    collection = Collection(
                        class_label=class_label,
                    )
                    collection.save()
                return JsonResponse({"success": True}, status=200)
            except Exception as e:
                return JsonResponse({"error": str(e)}, status=500)
        else:
            return JsonResponse({"error": "Invalid log type"}, status=400)
    else:
        return JsonResponse({"error": "Only POST requests allowed"}, status=405)
    

@login_required(login_url='login')
def get_collected(request):
    robot_id = request.GET.get('robot_id')
    robot = Robot.objects.get(api_key=robot_id)
    collected = Collection.objects.filter(robot=robot)
    d = []
    for collection in collected:
        d.append({
            "class_label": collection.class_label,
            "timestamp": collection.timestamp.strftime("%H:%M:%S"),
            "image": collection.image.url
        })
    return HttpResponse(json.dumps(d), status=200)

@login_required(login_url='login')
def annotate(request):
    template = loader.get_template("interface/annotate.html")
    return HttpResponse(template.render({}, request))

@login_required(login_url='login')
def upload_images(request):
    if request.method == 'POST':
        uploaded_files = request.FILES.getlist('images')
        d = {}
        for file in uploaded_files:
            # Get the file name
            file_name = file.name
            # Process each uploaded file
            # For example, you can save it to a directory or database
            # Here, we'll just print the file name
            print(file.name)
            annotation = Annotation(
                image=file,
                annotation="",
                timestamp=datetime.now()
            )
            annotation.save()
            d[file_name] = annotation.id
    return HttpResponse(json.dumps(d), status=200)

@login_required(login_url='login')
def save_annotation(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        print(data)
        annotation = Annotation.objects.get(id=data['image_id'])
        annotation.annotation = json.dumps({"x": data['x'], "y": data['y'], "width": data['width'], "height": data['height']})
        annotation.save()
    return HttpResponse(json.dumps({"success": True}), status=200)


@login_required(login_url='login')
def get_annotations(request):
    annotations = Annotation.objects.all()
    d = []
    for annotation in annotations:
        d.append({"id": annotation.id, "image": annotation.image.url, "annotation": json.loads(annotation.annotation)})
    return HttpResponse(json.dumps(d), status=200)

@csrf_exempt
def register_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')
        
        # Check if passwords match
        if password1 != password2:
            template = loader.get_template("interface/register.html")
            return HttpResponse(template.render({'error': 'Passwords do not match'}, request))
        
        # Check if username already exists
        if User.objects.filter(username=username).exists():
            template = loader.get_template("interface/register.html")
            return HttpResponse(template.render({'error': 'Username already exists'}, request))
        
        # Create user
        try:
            user = User.objects.create_user(username=username, email=email, password=password1)
            template = loader.get_template("interface/register.html")
            return HttpResponse(template.render({'success': 'Registration successful!'}, request))
        except Exception as e:
            template = loader.get_template("interface/register.html")
            return HttpResponse(template.render({'error': str(e)}, request))
    else:
        template = loader.get_template("interface/register.html")
        return HttpResponse(template.render({}, request))
    

@login_required(login_url='login')
def home(request):
    robots = Robot.objects.filter(user=request.user)
    template = loader.get_template("interface/home.html")
    d = []
    for robot in robots:
        d.append({
            "name": robot.name if robot.name else "",
            "active": robot.active if robot.active is not None else False,
            "litter_collected": Collection.objects.filter(robot=robot).count(),
            "uptime": f"{robot.uptime // 60} hrs {robot.uptime % 60} mins" if robot.uptime is not None else "0 hrs 0 mins",
            "longitude": robot.last_location.split(",")[1] if robot.last_location and "," in robot.last_location else "",
            "latitude": robot.last_location.split(",")[0] if robot.last_location and "," in robot.last_location else "",
            "active_colour": "#10b981" if robot.active else "#f97316",
            "api_key": robot.api_key
        })
    return HttpResponse(template.render({'robots': d}, request))


@login_required(login_url='login')
def get_litter_stats(request):
    # Return 'labels' and 'data' for the chart, with 'data' being the number of items collected for each class label
    collected = Collection.objects.all()
    labels = []
    data = []
    litter_map = {}
    for collection in collected:
        if collection.class_label not in litter_map:
            litter_map[collection.class_label] = 0
        litter_map[collection.class_label] += 1
    for label, count in litter_map.items():
        labels.append(label)
        data.append(count)
    print(json.dumps({"labels": labels, "data": data}))
    return JsonResponse({"labels": labels, "data": data}, status=200)

@login_required(login_url='login')
def get_recent_litter_stats(request):
    collected = Collection.objects.all()
    d = []
    for collection in collected:
        d.append({"timestamp": collection.timestamp.strftime("%Y-%m-%d %H:%M:%S")})
    print(d)
    return JsonResponse(d, safe=False, status=200)


@login_required(login_url='login')
def add_robot(request):
    template = loader.get_template("interface/add_robot.html")
    return HttpResponse(template.render({}, request))

def register_robot(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        print(data)
       
    return HttpResponse(json.dumps({"success": True}), status=200)

@csrf_exempt
def save_robot_key(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        print(data)
        robot = Robot(
            name=data['name'],
            api_key=data['registration_key'],
            user=request.user
        )
        robot.save()
    return HttpResponse(json.dumps({"success": True}), status=200)

@csrf_exempt
def get_robot_active(request):
    if request.method == 'GET':
        api_key = request.GET.get('api_key')
        if not api_key:
            return HttpResponse(json.dumps({"error": "API key is required"}), status=400)
        try:
            robot = Robot.objects.get(api_key=api_key)
            return HttpResponse(json.dumps({"active": robot.active}), status=200)
        except Robot.DoesNotExist:
            return HttpResponse(json.dumps({"error": "Invalid API key"}), status=404)
    else:
        return HttpResponse(json.dumps({"error": "Invalid request method"}), status=405)

@csrf_exempt
def update_camera_feed(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            api_key = data.get('api_key')
            image_data = data.get('image')
            
            if not all([api_key, image_data]):
                return HttpResponse(json.dumps({"error": "Missing required fields"}), status=400)
            
            try:
                
                # Update the robot's camera feed
                if api_key not in CAMERA_FEEDS:
                    CAMERA_FEEDS[api_key] = {}
                CAMERA_FEEDS[api_key] = image_data
                
                return HttpResponse(json.dumps({"success": True}), status=200)
            except Robot.DoesNotExist:
                return HttpResponse(json.dumps({"error": "Invalid API key"}), status=404)
        except Exception as e:
            return HttpResponse(json.dumps({"error": str(e)}), status=500)
    else:
        return HttpResponse(json.dumps({"error": "Only POST requests allowed"}), status=405)

@login_required(login_url='login')
@csrf_exempt
def get_camera_feed(request):
    if request.method == 'GET':
        robot_id = request.GET.get('robot_id')
        robot = Robot.objects.get(api_key=robot_id)
        if robot.user != request.user:
            return HttpResponse(json.dumps({"error": "Unauthorized"}), status=401)
        if robot_id in CAMERA_FEEDS:
            return JsonResponse({
                "image_data": CAMERA_FEEDS[robot_id],
                "timestamp": datetime.now().isoformat()
            })
        return JsonResponse({"error": "No feed available"}, status=404)
    else:
        return HttpResponse(json.dumps({"error": "Invalid request method"}), status=405)
    
@csrf_exempt
def start_robot(request):
    try:
        if request.method == 'POST':
            data = json.loads(request.body)
            print(data)
            robot = Robot.objects.get(api_key=data['api_key'])
            robot.active = True
            robot.save()
        return HttpResponse(json.dumps({"success": True}), status=200)
    except Exception as e:
        return HttpResponse(json.dumps({"error": str(e)}), status=500)


@csrf_exempt
def stop_robot(request):
    try:
        if request.method == 'POST':
            data = json.loads(request.body)
            print(data)
            robot = Robot.objects.get(api_key=data['api_key'])
            robot.active = False
            robot.save()
        return HttpResponse(json.dumps({"success": True}), status=200)
    except Exception as e:
        return HttpResponse(json.dumps({"error": str(e)}), status=500)
