from flask import render_template, Flask
from flask_login import login_required


def setup(app: Flask):

    @app.route('/modules')
    @login_required
    def modules():
        modules_data = get_modules_data()
        return render_template('modules.html', modules=modules_data)

    def get_modules_data():
        return [
            {
                'title': 'Boneage',
                'description': 'This module predicts the age of patients up to 18 years using hand X-rays, with a MAE of '
                               '6.5 months.',
                'image': 'img/module1.webp',
                'link': 'boneage',
            },
            {
                'title': 'Pneumothorax segmentation',
                'description': 'This module is designed to accurately segment and identify areas affected by pneumothorax '
                               'in X-ray images, enhancing diagnostic precision for medical professionals.',
                'image': 'img/module2.webp',
                'link': 'pneumothorax',
            },
            # Add more modules as needed
        ]