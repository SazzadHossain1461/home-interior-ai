from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_admin import Admin, AdminIndexView, expose
from flask_admin.contrib.sqlalchemy import ModelView
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import os
import sys

# Add parent directory to path to import from backend
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///interior_design.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'admin_login'

# Import models from backend
from backend.app import DesignRequest, db as backend_db

# Admin User Model
class AdminUser(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128))
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

@login_manager.user_loader
def load_user(user_id):
    return AdminUser.query.get(int(user_id))

# Custom Admin Index View
class CustomAdminIndexView(AdminIndexView):
    @expose('/')
    def index(self):
        if not current_user.is_authenticated:
            return redirect(url_for('admin_login'))
        
        # Get statistics
        total_designs = DesignRequest.query.count()
        pending_designs = DesignRequest.query.filter_by(status='pending').count()
        completed_designs = DesignRequest.query.filter_by(status='completed').count()
        
        recent_designs = DesignRequest.query.order_by(DesignRequest.created_at.desc()).limit(10).all()
        
        return self.render('admin/index.html',
                         total_designs=total_designs,
                         pending_designs=pending_designs,
                         completed_designs=completed_designs,
                         recent_designs=recent_designs)

# Custom Model Views
class DesignRequestAdmin(ModelView):
    column_list = ['id', 'user_id', 'room_type', 'style_preference', 'status', 'created_at']
    column_filters = ['room_type', 'style_preference', 'status', 'created_at']
    column_searchable_list = ['user_id', 'room_type']
    column_sortable_list = ['id', 'created_at', 'status']
    
    can_create = False
    can_edit = True
    can_delete = True
    
    column_labels = {
        'id': 'ID',
        'user_id': 'User ID',
        'room_type': 'Room Type',
        'style_preference': 'Style Preference',
        'created_at': 'Created At',
        'status': 'Status'
    }

class AdminUserAdmin(ModelView):
    column_list = ['id', 'username', 'email', 'is_active', 'created_at', 'last_login']
    column_filters = ['is_active', 'created_at']
    column_searchable_list = ['username', 'email']
    
    can_create = True
    can_edit = True
    can_delete = False
    
    def on_model_change(self, form, model, is_created):
        if is_created and form.password.data:
            model.set_password(form.password.data)

# Initialize Flask-Admin
admin = Admin(app, name='Home Interior AI Admin', template_mode='bootstrap4', index_view=CustomAdminIndexView())

# Add views
admin.add_view(DesignRequestAdmin(DesignRequest, db.session, name='Design Requests'))
admin.add_view(AdminUserAdmin(AdminUser, db.session, name='Admin Users'))

# Routes
@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        user = AdminUser.query.filter_by(username=username).first()
        
        if user and user.check_password(password) and user.is_active:
            login_user(user)
            user.last_login = datetime.utcnow()
            db.session.commit()
            return redirect(url_for('admin.index'))
        else:
            flash('Invalid username or password', 'error')
    
    return render_template('admin/login.html')

@app.route('/admin/logout')
@login_required
def admin_logout():
    logout_user()
    return redirect(url_for('admin_login'))

@app.route('/admin/api/stats')
@login_required
def api_stats():
    """API endpoint for dashboard statistics"""
    stats = {
        'total_designs': DesignRequest.query.count(),
        'pending_designs': DesignRequest.query.filter_by(status='pending').count(),
        'completed_designs': DesignRequest.query.filter_by(status='completed').count(),
        'total_users': len(set(d.user_id for d in DesignRequest.query.all())),
        'recent_activity': [
            {
                'id': d.id,
                'user_id': d.user_id,
                'room_type': d.room_type,
                'status': d.status,
                'created_at': d.created_at.isoformat()
            }
            for d in DesignRequest.query.order_by(DesignRequest.created_at.desc()).limit(5).all()
        ]
    }
    return jsonify(stats)

@app.route('/admin/api/designs/<int:design_id>')
@login_required
def api_design_detail(design_id):
    """API endpoint for design details"""
    design = DesignRequest.query.get_or_404(design_id)
    return jsonify({
        'id': design.id,
        'user_id': design.user_id,
        'room_type': design.room_type,
        'style_preference': design.style_preference,
        'status': design.status,
        'created_at': design.created_at.isoformat(),
        'has_original_image': bool(design.original_image),
        'has_generated_design': bool(design.generated_design)
    })

# Create default admin user if none exists
def create_default_admin():
    if not AdminUser.query.first():
        admin_user = AdminUser(
            username='admin',
            email='admin@example.com'
        )
        admin_user.set_password('admin123')
        db.session.add(admin_user)
        db.session.commit()
        print("Default admin user created - username: admin, password: admin123")

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        create_default_admin()
    app.run(debug=True, host='0.0.0.0', port=5001)