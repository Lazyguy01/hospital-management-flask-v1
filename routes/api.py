from flask import Blueprint, jsonify, request
from flask_restful import Api, Resource, reqparse
from models import db, Appointment

api_bp = Blueprint('api', __name__)
api = Api(api_bp)

class AppointmentAPI(Resource):
    def get(self, id=None):
        if id:
            app = Appointment.query.get_or_404(id)
            return jsonify({'appointment': app.as_dict()})
        apps = Appointment.query.all()
        return jsonify({'appointments': [a.as_dict() for a in apps]})

    def post(self):
        parser = reqparse.RequestParser()
        parser.add_argument('patient_id', type=int, required=True)
        parser.add_argument('doctor_id', type=int, required=True)
        parser.add_argument('date', type=str, required=True)
        parser.add_argument('time', type=str, required=True)
        args = parser.parse_args()
        # Conflict check here too
        new_app = Appointment(**args)
        db.session.add(new_app)
        db.session.commit()
        return jsonify({'message': 'Created', 'id': new_app.id}), 201

    def put(self, id):
        app = Appointment.query.get_or_404(id)
        data = request.json
        for key, value in data.items():
            setattr(app, key, value)
        db.session.commit()
        return jsonify({'message': 'Updated'})

    def delete(self, id):
        app = Appointment.query.get_or_404(id)
        db.session.delete(app)
        db.session.commit()
        return jsonify({'message': 'Deleted'})

api.add_resource(AppointmentAPI, '/appointments/<int:id>', '/appointments')