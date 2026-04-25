from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash, check_password_hash
import os

app = Flask(__name__)
CORS(app)

app.config['SECRET_KEY'] = 'chronoledger-secret-key-2024'
app.config['JWT_SECRET_KEY'] = 'chronoledger-jwt-secret-key-2024'
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(days=7)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///chronoledger.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

jwt = JWTManager(app)
db = SQLAlchemy(app)

from models import User, Project, Task, TimeEntry, Tag

with app.app_context():
    db.create_all()

@app.route('/api/register', methods=['POST'])
def register():
    data = request.get_json()
    username = data.get('username')
    email = data.get('email')
    password = data.get('password')
    
    if not username or not email or not password:
        return jsonify({'error': '缺少必要字段'}), 400
    
    if User.query.filter_by(username=username).first():
        return jsonify({'error': '用户名已存在'}), 400
    
    if User.query.filter_by(email=email).first():
        return jsonify({'error': '邮箱已被注册'}), 400
    
    user = User(
        username=username,
        email=email,
        password_hash=generate_password_hash(password)
    )
    db.session.add(user)
    db.session.commit()
    
    access_token = create_access_token(identity=user.id)
    return jsonify({
        'message': '注册成功',
        'access_token': access_token,
        'user': user.to_dict()
    }), 201

@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    
    if not username or not password:
        return jsonify({'error': '缺少用户名或密码'}), 400
    
    user = User.query.filter_by(username=username).first()
    if not user:
        user = User.query.filter_by(email=username).first()
    
    if not user or not check_password_hash(user.password_hash, password):
        return jsonify({'error': '用户名或密码错误'}), 401
    
    access_token = create_access_token(identity=user.id)
    return jsonify({
        'message': '登录成功',
        'access_token': access_token,
        'user': user.to_dict()
    }), 200

@app.route('/api/user', methods=['GET'])
@jwt_required()
def get_user():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    if not user:
        return jsonify({'error': '用户不存在'}), 404
    return jsonify(user.to_dict())

@app.route('/api/user', methods=['PUT'])
@jwt_required()
def update_user():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    if not user:
        return jsonify({'error': '用户不存在'}), 404
    
    data = request.get_json()
    if 'username' in data:
        existing = User.query.filter_by(username=data['username']).first()
        if existing and existing.id != user_id:
            return jsonify({'error': '用户名已存在'}), 400
        user.username = data['username']
    
    if 'email' in data:
        existing = User.query.filter_by(email=data['email']).first()
        if existing and existing.id != user_id:
            return jsonify({'error': '邮箱已被注册'}), 400
        user.email = data['email']
    
    if 'avatar' in data:
        user.avatar = data['avatar']
    
    if 'password' in data and data['password']:
        user.password_hash = generate_password_hash(data['password'])
    
    db.session.commit()
    return jsonify(user.to_dict())

@app.route('/api/projects', methods=['GET'])
@jwt_required()
def get_projects():
    user_id = get_jwt_identity()
    projects = Project.query.filter_by(user_id=user_id).all()
    return jsonify([p.to_dict() for p in projects])

@app.route('/api/projects', methods=['POST'])
@jwt_required()
def create_project():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    name = data.get('name')
    if not name:
        return jsonify({'error': '项目名称不能为空'}), 400
    
    project = Project(
        name=name,
        color=data.get('color', '#3b82f6'),
        description=data.get('description', ''),
        user_id=user_id
    )
    db.session.add(project)
    db.session.commit()
    return jsonify(project.to_dict()), 201

@app.route('/api/projects/<int:project_id>', methods=['GET'])
@jwt_required()
def get_project(project_id):
    user_id = get_jwt_identity()
    project = Project.query.filter_by(id=project_id, user_id=user_id).first()
    if not project:
        return jsonify({'error': '项目不存在'}), 404
    return jsonify(project.to_dict())

@app.route('/api/projects/<int:project_id>', methods=['PUT'])
@jwt_required()
def update_project(project_id):
    user_id = get_jwt_identity()
    project = Project.query.filter_by(id=project_id, user_id=user_id).first()
    if not project:
        return jsonify({'error': '项目不存在'}), 404
    
    data = request.get_json()
    if 'name' in data:
        project.name = data['name']
    if 'color' in data:
        project.color = data['color']
    if 'description' in data:
        project.description = data['description']
    
    db.session.commit()
    return jsonify(project.to_dict())

@app.route('/api/projects/<int:project_id>', methods=['DELETE'])
@jwt_required()
def delete_project(project_id):
    user_id = get_jwt_identity()
    project = Project.query.filter_by(id=project_id, user_id=user_id).first()
    if not project:
        return jsonify({'error': '项目不存在'}), 404
    
    db.session.delete(project)
    db.session.commit()
    return jsonify({'message': '项目已删除'})

@app.route('/api/projects/<int:project_id>/tasks', methods=['GET'])
@jwt_required()
def get_tasks(project_id):
    user_id = get_jwt_identity()
    project = Project.query.filter_by(id=project_id, user_id=user_id).first()
    if not project:
        return jsonify({'error': '项目不存在'}), 404
    
    tasks = Task.query.filter_by(project_id=project_id).all()
    return jsonify([t.to_dict() for t in tasks])

@app.route('/api/projects/<int:project_id>/tasks', methods=['POST'])
@jwt_required()
def create_task(project_id):
    user_id = get_jwt_identity()
    project = Project.query.filter_by(id=project_id, user_id=user_id).first()
    if not project:
        return jsonify({'error': '项目不存在'}), 404
    
    data = request.get_json()
    name = data.get('name')
    if not name:
        return jsonify({'error': '任务名称不能为空'}), 400
    
    task = Task(
        name=name,
        description=data.get('description', ''),
        project_id=project_id
    )
    db.session.add(task)
    db.session.commit()
    
    tag_names = data.get('tags', [])
    for tag_name in tag_names:
        tag = Tag.query.filter_by(name=tag_name, user_id=user_id).first()
        if not tag:
            tag = Tag(name=tag_name, user_id=user_id)
            db.session.add(tag)
        if tag not in task.tags:
            task.tags.append(tag)
    
    db.session.commit()
    return jsonify(task.to_dict()), 201

@app.route('/api/tasks/<int:task_id>', methods=['PUT'])
@jwt_required()
def update_task(task_id):
    user_id = get_jwt_identity()
    task = Task.query.get(task_id)
    if not task or task.project.user_id != user_id:
        return jsonify({'error': '任务不存在'}), 404
    
    data = request.get_json()
    if 'name' in data:
        task.name = data['name']
    if 'description' in data:
        task.description = data['description']
    
    if 'tags' in data:
        task.tags = []
        for tag_name in data['tags']:
            tag = Tag.query.filter_by(name=tag_name, user_id=user_id).first()
            if not tag:
                tag = Tag(name=tag_name, user_id=user_id)
                db.session.add(tag)
            task.tags.append(tag)
    
    db.session.commit()
    return jsonify(task.to_dict())

@app.route('/api/tasks/<int:task_id>', methods=['DELETE'])
@jwt_required()
def delete_task(task_id):
    user_id = get_jwt_identity()
    task = Task.query.get(task_id)
    if not task or task.project.user_id != user_id:
        return jsonify({'error': '任务不存在'}), 404
    
    db.session.delete(task)
    db.session.commit()
    return jsonify({'message': '任务已删除'})

@app.route('/api/tags', methods=['GET'])
@jwt_required()
def get_tags():
    user_id = get_jwt_identity()
    tags = Tag.query.filter_by(user_id=user_id).all()
    return jsonify([t.to_dict() for t in tags])

@app.route('/api/time-entries', methods=['GET'])
@jwt_required()
def get_time_entries():
    user_id = get_jwt_identity()
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    project_id = request.args.get('project_id')
    task_id = request.args.get('task_id')
    tags = request.args.getlist('tags')
    offset = request.args.get('offset', type=int)
    limit = request.args.get('limit', type=int)
    sort_by = request.args.get('sort_by', 'start_time')
    sort_order = request.args.get('sort_order', 'desc')
    
    query = TimeEntry.query.join(Task).join(Project).filter(Project.user_id == user_id)
    
    if start_date:
        start_dt = datetime.strptime(start_date, '%Y-%m-%d')
        query = query.filter(TimeEntry.start_time >= start_dt)
    if end_date:
        end_dt = datetime.strptime(end_date, '%Y-%m-%d') + timedelta(days=1)
        query = query.filter(TimeEntry.start_time < end_dt)
    if project_id:
        query = query.filter(Task.project_id == int(project_id))
    if task_id:
        query = query.filter(TimeEntry.task_id == int(task_id))
    
    if tags and len(tags) > 0:
        from models import task_tags
        query = query.join(task_tags, Task.id == task_tags.c.task_id).join(
            Tag, Tag.id == task_tags.c.tag_id
        ).filter(Tag.name.in_(tags))
        query = query.distinct()
    
    total = query.count()
    
    from sqlalchemy import func
    duration_expr = (func.julianday(TimeEntry.end_time) - func.julianday(TimeEntry.start_time)) * 86400
    total_duration_seconds = query.with_entities(func.sum(duration_expr)).scalar() or 0
    total_hours = round(total_duration_seconds / 3600, 2)
    
    if sort_by == 'duration':
        duration_expr = (func.julianday(TimeEntry.end_time) - func.julianday(TimeEntry.start_time)) * 86400
        if sort_order == 'desc':
            query = query.order_by(duration_expr.desc())
        else:
            query = query.order_by(duration_expr.asc())
    else:
        if sort_order == 'desc':
            query = query.order_by(TimeEntry.start_time.desc())
        else:
            query = query.order_by(TimeEntry.start_time.asc())
    
    if offset is not None and offset >= 0:
        query = query.offset(offset)
    if limit is not None and limit > 0:
        query = query.limit(limit)
    
    entries = query.all()
    
    return jsonify({
        'total': total,
        'total_hours': total_hours,
        'offset': offset,
        'limit': limit,
        'sort_by': sort_by,
        'sort_order': sort_order,
        'data': [e.to_dict() for e in entries]
    })

@app.route('/api/time-entries', methods=['POST'])
@jwt_required()
def create_time_entry():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    start_time = data.get('start_time')
    end_time = data.get('end_time')
    task_id = data.get('task_id')
    
    if not start_time or not end_time or not task_id:
        return jsonify({'error': '缺少必要字段'}), 400
    
    task = Task.query.get(task_id)
    if not task or task.project.user_id != user_id:
        return jsonify({'error': '任务不存在'}), 404
    
    try:
        start_dt = datetime.strptime(start_time, '%Y-%m-%d %H:%M:%S')
        end_dt = datetime.strptime(end_time, '%Y-%m-%d %H:%M:%S')
    except ValueError:
        try:
            start_dt = datetime.strptime(start_time, '%Y-%m-%dT%H:%M:%S')
            end_dt = datetime.strptime(end_time, '%Y-%m-%dT%H:%M:%S')
        except ValueError:
            return jsonify({'error': '时间格式错误'}), 400
    
    if start_dt >= end_dt:
        return jsonify({'error': '开始时间必须早于结束时间'}), 400
    
    entry = TimeEntry(
        start_time=start_dt,
        end_time=end_dt,
        notes=data.get('notes', ''),
        task_id=task_id
    )
    db.session.add(entry)
    db.session.commit()
    return jsonify(entry.to_dict()), 201

@app.route('/api/time-entries/<int:entry_id>', methods=['GET'])
@jwt_required()
def get_time_entry(entry_id):
    user_id = get_jwt_identity()
    entry = TimeEntry.query.get(entry_id)
    if not entry or entry.task.project.user_id != user_id:
        return jsonify({'error': '记录不存在'}), 404
    return jsonify(entry.to_dict())

@app.route('/api/time-entries/<int:entry_id>', methods=['PUT'])
@jwt_required()
def update_time_entry(entry_id):
    user_id = get_jwt_identity()
    entry = TimeEntry.query.get(entry_id)
    if not entry or entry.task.project.user_id != user_id:
        return jsonify({'error': '记录不存在'}), 404
    
    data = request.get_json()
    
    if 'start_time' in data:
        try:
            entry.start_time = datetime.strptime(data['start_time'], '%Y-%m-%d %H:%M:%S')
        except ValueError:
            try:
                entry.start_time = datetime.strptime(data['start_time'], '%Y-%m-%dT%H:%M:%S')
            except ValueError:
                return jsonify({'error': '时间格式错误'}), 400
    
    if 'end_time' in data:
        try:
            entry.end_time = datetime.strptime(data['end_time'], '%Y-%m-%d %H:%M:%S')
        except ValueError:
            try:
                entry.end_time = datetime.strptime(data['end_time'], '%Y-%m-%dT%H:%M:%S')
            except ValueError:
                return jsonify({'error': '时间格式错误'}), 400
    
    if 'notes' in data:
        entry.notes = data['notes']
    
    if 'task_id' in data:
        task = Task.query.get(data['task_id'])
        if not task or task.project.user_id != user_id:
            return jsonify({'error': '任务不存在'}), 404
        entry.task_id = data['task_id']
    
    db.session.commit()
    return jsonify(entry.to_dict())

@app.route('/api/time-entries/<int:entry_id>', methods=['DELETE'])
@jwt_required()
def delete_time_entry(entry_id):
    user_id = get_jwt_identity()
    entry = TimeEntry.query.get(entry_id)
    if not entry or entry.task.project.user_id != user_id:
        return jsonify({'error': '记录不存在'}), 404
    
    db.session.delete(entry)
    db.session.commit()
    return jsonify({'message': '记录已删除'})

@app.route('/api/stats/dashboard', methods=['GET'])
@jwt_required()
def dashboard_stats():
    user_id = get_jwt_identity()
    today = datetime.now().date()
    week_start = today - timedelta(days=today.weekday())
    month_start = today.replace(day=1)
    
    def get_total_hours(start_date, end_date):
        entries = TimeEntry.query.join(Task).join(Project).filter(
            Project.user_id == user_id,
            TimeEntry.start_time >= start_date,
            TimeEntry.start_time < end_date
        ).all()
        total_seconds = sum((e.end_time - e.start_time).total_seconds() for e in entries)
        return round(total_seconds / 3600, 2)
    
    today_hours = get_total_hours(
        datetime.combine(today, datetime.min.time()),
        datetime.combine(today, datetime.min.time()) + timedelta(days=1)
    )
    week_hours = get_total_hours(
        datetime.combine(week_start, datetime.min.time()),
        datetime.combine(today, datetime.min.time()) + timedelta(days=1)
    )
    month_hours = get_total_hours(
        datetime.combine(month_start, datetime.min.time()),
        datetime.combine(today, datetime.min.time()) + timedelta(days=1)
    )
    
    project_hours = db.session.query(
        Project.id,
        Project.name,
        Project.color,
        db.func.sum(TimeEntry.end_time - TimeEntry.start_time).label('total_time')
    ).join(Task).join(TimeEntry).filter(
        Project.user_id == user_id,
        TimeEntry.start_time >= datetime.combine(week_start, datetime.min.time())
    ).group_by(Project.id).order_by(db.text('total_time DESC')).all()
    
    top_projects = []
    for p in project_hours:
        hours = p.total_time.total_seconds() / 3600 if p.total_time else 0
        top_projects.append({
            'id': p.id,
            'name': p.name,
            'color': p.color,
            'hours': round(hours, 2)
        })
    
    daily_trend = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        day_start = datetime.combine(day, datetime.min.time())
        day_end = day_start + timedelta(days=1)
        
        entries = TimeEntry.query.join(Task).join(Project).filter(
            Project.user_id == user_id,
            TimeEntry.start_time >= day_start,
            TimeEntry.start_time < day_end
        ).all()
        
        total_seconds = sum((e.end_time - e.start_time).total_seconds() for e in entries)
        daily_trend.append({
            'date': day.strftime('%Y-%m-%d'),
            'hours': round(total_seconds / 3600, 2)
        })
    
    return jsonify({
        'today_hours': today_hours,
        'week_hours': week_hours,
        'month_hours': month_hours,
        'top_projects': top_projects,
        'daily_trend': daily_trend
    })

@app.route('/api/stats/projects', methods=['GET'])
@jwt_required()
def project_stats():
    user_id = get_jwt_identity()
    period = request.args.get('period', 'week')
    today = datetime.now().date()
    
    if period == 'week':
        start_date = today - timedelta(days=today.weekday())
    elif period == 'month':
        start_date = today.replace(day=1)
    else:
        start_date = today
    
    project_data = db.session.query(
        Project.id,
        Project.name,
        Project.color,
        db.func.sum(TimeEntry.end_time - TimeEntry.start_time).label('total_time')
    ).join(Task).join(TimeEntry).filter(
        Project.user_id == user_id,
        TimeEntry.start_time >= datetime.combine(start_date, datetime.min.time())
    ).group_by(Project.id).all()
    
    pie_data = []
    bar_data = []
    total_hours = 0
    
    for p in project_data:
        hours = p.total_time.total_seconds() / 3600 if p.total_time else 0
        total_hours += hours
        pie_data.append({
            'id': p.id,
            'name': p.name,
            'color': p.color,
            'hours': round(hours, 2)
        })
    
    for d in pie_data:
        d['percentage'] = round((d['hours'] / total_hours * 100) if total_hours > 0 else 0, 1)
    
    if period == 'week':
        days = 7
        labels = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
    else:
        days = 30
        labels = [f'{i+1}日' for i in range(30)]
    
    for project in pie_data:
        daily_hours = []
        for i in range(days):
            day = start_date + timedelta(days=i)
            day_start = datetime.combine(day, datetime.min.time())
            day_end = day_start + timedelta(days=1)
            
            entries = TimeEntry.query.join(Task).join(Project).filter(
                Project.id == project['id'],
                TimeEntry.start_time >= day_start,
                TimeEntry.start_time < day_end
            ).all()
            
            total_seconds = sum((e.end_time - e.start_time).total_seconds() for e in entries)
            daily_hours.append(round(total_seconds / 3600, 2))
        
        bar_data.append({
            'id': project['id'],
            'name': project['name'],
            'color': project['color'],
            'daily_hours': daily_hours
        })
    
    return jsonify({
        'pie_data': pie_data,
        'bar_data': bar_data,
        'labels': labels,
        'period': period
    })

@app.route('/api/stats/report', methods=['GET'])
@jwt_required()
def generate_report():
    user_id = get_jwt_identity()
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    report_type = request.args.get('type', 'weekly')
    
    if not start_date or not end_date:
        today = datetime.now().date()
        if report_type == 'weekly':
            start_date = (today - timedelta(days=today.weekday())).strftime('%Y-%m-%d')
            end_date = today.strftime('%Y-%m-%d')
        else:
            start_date = today.replace(day=1).strftime('%Y-%m-%d')
            end_date = today.strftime('%Y-%m-%d')
    
    start_dt = datetime.strptime(start_date, '%Y-%m-%d')
    end_dt = datetime.strptime(end_date, '%Y-%m-%d') + timedelta(days=1)
    
    entries = TimeEntry.query.join(Task).join(Project).filter(
        Project.user_id == user_id,
        TimeEntry.start_time >= start_dt,
        TimeEntry.start_time < end_dt
    ).order_by(TimeEntry.start_time).all()
    
    project_summary = {}
    total_hours = 0
    
    for entry in entries:
        project_id = entry.task.project.id
        project_name = entry.task.project.name
        project_color = entry.task.project.color
        task_name = entry.task.name
        
        duration_hours = (entry.end_time - entry.start_time).total_seconds() / 3600
        total_hours += duration_hours
        
        if project_id not in project_summary:
            project_summary[project_id] = {
                'id': project_id,
                'name': project_name,
                'color': project_color,
                'hours': 0,
                'tasks': {}
            }
        
        project_summary[project_id]['hours'] += duration_hours
        
        if entry.task.id not in project_summary[project_id]['tasks']:
            project_summary[project_id]['tasks'][entry.task.id] = {
                'id': entry.task.id,
                'name': task_name,
                'hours': 0
            }
        project_summary[project_id]['tasks'][entry.task.id]['hours'] += duration_hours
    
    daily_summary = []
    current = start_dt.date()
    while current <= end_dt.date() - timedelta(days=1):
        day_start = datetime.combine(current, datetime.min.time())
        day_end = day_start + timedelta(days=1)
        
        day_entries = [e for e in entries if day_start <= e.start_time < day_end]
        day_hours = sum((e.end_time - e.start_time).total_seconds() / 3600 for e in day_entries)
        
        daily_summary.append({
            'date': current.strftime('%Y-%m-%d'),
            'hours': round(day_hours, 2),
            'entry_count': len(day_entries)
        })
        current += timedelta(days=1)
    
    projects_list = list(project_summary.values())
    for p in projects_list:
        p['hours'] = round(p['hours'], 2)
        p['tasks'] = list(p['tasks'].values())
        for t in p['tasks']:
            t['hours'] = round(t['hours'], 2)
    
    return jsonify({
        'start_date': start_date,
        'end_date': end_date,
        'total_hours': round(total_hours, 2),
        'entry_count': len(entries),
        'projects': projects_list,
        'daily_summary': daily_summary
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)
