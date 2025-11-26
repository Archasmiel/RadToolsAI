import os
from datetime import datetime

from PIL import Image
from flask import render_template, redirect, flash, request, send_file, Flask
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename

from boneage import bone_age_model, generate_pdf, read_dicom, format_age, predict, convert_to_years
from src import utility
from src.services import plt, db
from src.db_models import ResearchLog


def setup(app: Flask):

    @app.route('/boneage', methods=['GET', 'POST'])
    @login_required
    def boneage():
        if request.method == 'POST':
            if 'predict_and_report' in request.form:
                if 'file' not in request.files:
                    flash('No file part', 'danger')
                    return redirect(request.url)

                file = request.files['file']

                if file.filename == '':
                    flash('No selected file', 'danger')
                    return redirect(request.url)

                if not utility.allowed_file(file.filename) or not utility.validate_mime_type(file):
                    flash('Invalid file format or MIME type. Allowed formats are jpg, jpeg, png, dcm.', 'danger')
                    return redirect(request.url)

                if not utility.validate_image_content(file):
                    flash('Invalid file content.', 'danger')
                    return redirect(request.url)

                gender = request.form.get('gender', 0)
                gender = 1 if gender == 'male' else 0

                user_folder = utility.create_user_folder(current_user.unique_id)
                boneage_folder = utility.create_module_folder(user_folder, 'boneage')
                research_folder = utility.create_research_folder(boneage_folder)

                filename = secure_filename(file.filename)
                filepath = os.path.join(research_folder, filename)

                try:
                    if file.filename.endswith('.dcm'):
                        image_array = read_dicom(file)[0]
                        plt.imsave(filepath.replace('.dcm', '.png'), image_array, cmap=plt.cm.gray)
                        img = Image.open(filepath.replace('.dcm', '.png'))
                    else:
                        file.save(filepath)
                        img = Image.open(filepath)

                    img = img.convert('RGB')

                    prediction = format_age(predict(model=bone_age_model, img=img, gender=gender))

                    birth_date_str = request.form.get('birth_date')
                    scan_date_str = request.form.get('scan_date')
                    birth_date = datetime.strptime(birth_date_str, '%Y-%m-%d')
                    scan_date = datetime.strptime(scan_date_str, '%Y-%m-%d')
                    real_age = (scan_date - birth_date).days / 365.25

                    predicted_boneage = convert_to_years(prediction)
                    hand_xray_path = filepath

                    if file.filename.endswith('.dcm'):
                        hand_xray_path = hand_xray_path.replace('.dcm', '.png')

                    document_path = os.path.join(research_folder, 'boneage_report.pdf')
                    generate_pdf(real_age, predicted_boneage, hand_xray_path, document_path)
                    mimetype = 'application/pdf'
                    download_name = 'boneage_report.pdf'

                    new_log = ResearchLog(username=current_user.username, research_name='Bone Age Prediction',
                                          user_id=current_user.id)
                    db.session.add(new_log)
                    db.session.commit()

                    return send_file(
                        document_path,
                        as_attachment=True,
                        download_name=download_name,
                        mimetype=mimetype
                    )

                except ValueError as e:
                    flash('No DICOM images found or error processing the file. Please check your input.', 'danger')
                    return redirect(request.url)

        return render_template('/boneage.html', user_id=current_user.id)
