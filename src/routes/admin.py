from flask import render_template, Flask
from flask_login import login_required, current_user

from src.db_models import User, ResearchLog
from src.services import admin_logger, db
from src.utility import admin_required


def setup(app: Flask):

    @app.route('/admin')
    @login_required
    @admin_required
    def admin():
        admin_logger.info('Admin access attempt by user: %s',
                          current_user.username)  # Логирование попытки входа в админку
        users = User.query.all()
        research_logs = ResearchLog.query.order_by(ResearchLog.date.desc()).limit(40).all()

        research_counts = db.session.query(
            ResearchLog.research_name, db.func.count(ResearchLog.research_name)
        ).group_by(ResearchLog.research_name).all()

        research_names = [research[0] for research in research_counts]
        research_values = [research[1] for research in research_counts]

        return render_template('admin.html', users=users, research_logs=research_logs, research_names=research_names,
                               research_values=research_values)
