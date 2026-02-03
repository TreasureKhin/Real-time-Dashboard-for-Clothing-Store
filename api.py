from flask import Flask
from flask_restful import reqparse, abort, Api, Resource
from firebase_client import db


app = Flask(__name__)
api = Api(app)


compute_forcing_terms = {
    'forcing_term1': {'forcing_term': '0.9'},
    'forcing_term2': {'forcing_term': '0.1'}
}

def abort_if_forcing_term_doesnt_exist(forcing_term_id):
    if forcing_term_id not in compute_forcing_terms:
        abort(404, message="Forcing term {} doesn't exist".format(forcing_term_id))

parser = reqparse.RequestParser()
parser.add_argument('forcing_term')

# ForcingTerm
# shows a single forcing term item and lets you delete a forcing term item
class ForcingTerm(Resource):
    def get(self, forcing_term_id):
        abort_if_forcing_term_doesnt_exist(forcing_term_id)
        return compute_forcing_terms[forcing_term_id]

    def delete(self, forcing_term_id):
        abort_if_forcing_term_doesnt_exist(forcing_term_id)
        del compute_forcing_terms[forcing_term_id]
        return '', 204

    def put(self, forcing_term_id):
        args = parser.parse_args()
        forcing_term = {'forcing_term': args['forcing_term']}
        compute_forcing_terms[forcing_term_id] = forcing_term
        return forcing_term, 201

# ForcingTermList
# shows a list of all forcing terms, and lets you POST to compute forcing term
import numpy as np

class ForcingTermList(Resource):
    def get(self):
        docs = db.collection("forcing_terms").stream()
        result = {}
        for doc in docs:
            data = doc.to_dict()
            result[doc.id] = {"forcing_term": str(data["forcing_term"])}
        return result


    def post(self):
        dl_parser = reqparse.RequestParser()
        dl_parser.add_argument('A', type=float, required=True, help='A must be a float value', location='form')
        dl_parser.add_argument('B', type=float, required=True, help='B must be a float value', location='form')
        dl_parser.add_argument('C', type=float, required=True, help='C must be a float value', location='form')
        args = dl_parser.parse_args()

        # Generate a new forcing_term_id
        max_id = 0
        for key in compute_forcing_terms.keys():
            if key.startswith('forcing_term'):
                try:
                    num = int(key.lstrip('forcing_term'))
                    max_id = max(max_id, num)
                except ValueError:
                    continue
        forcing_term_id = f'forcing_term{max_id + 1}'

        # Model parameters
        dt = 0.01  # Time step
        eta = 0.9
        alpha = 0.7
        beta = 0.5
        array_length = 800  # Fixed number of time steps


        # Hidden layer
        Avoider =  np.zeros(array_length)
        LoveMarks = np.zeros(array_length)
        PickyBuyer = np.zeros(array_length)
        CasualBrowser =  np.zeros(array_length)
        Churn =  np.zeros(array_length)
        Buy =  np.zeros(array_length)

        # Outputs
        Avoid =  np.zeros(array_length)
        Expect =  np.zeros(array_length)

        # Forcing term
        forcing_term = np.zeros(800)

        Avoider[0] = args['A'] * (1 -args['B']) #check if A=1 high price ,B=0 weak brand, Avoidrer =1
        LoveMarks[0] = alpha * args['C'] + (1 - alpha) *  args['B']
        PickyBuyer[0] = beta * args['A'] + (1 - beta) *  args['B']
        CasualBrowser[0] = (1 - args['A']) * (1 -  args['B']) *  args['C']

        Churn[0] = Avoider[0] + 0.5 * PickyBuyer[0]
        Buy[0] = LoveMarks[0] + 0.5 * CasualBrowser[0]
        Avoid[0] = Avoider[0] + 0.3 * Churn[0]
        Expect[0] = 0.5 * PickyBuyer[0] + 0.5 * LoveMarks[0]

        forcing_term[0] = 0.1


        for t in range(1, array_length):
            Avoider[t] =  args['A'] * (1 -  args['B'])
            LoveMarks[t] = alpha * args['B'] + (1 - alpha) * args['C']
            PickyBuyer[t] = beta *  args['A'] + (1 - beta) *  args['B']
            CasualBrowser[t] = (1 -  args['A']) * (1 -  args['B']) *  args['C']

            Churn[t] = Avoider[t] + 0.5 * PickyBuyer[t]
            Buy[t] = LoveMarks[t] + 0.5 * CasualBrowser[t]
            Avoid[t] = Avoider[t] + 0.3 * Churn[t]
            Expect[t] = 0.5 * PickyBuyer[t] + 0.5 * LoveMarks[t]

            # Forcing term based on Churn and Buy
            S = Churn[t] * (1 - Buy[t])
            forcing_term[t] = forcing_term[t-1] + eta * (S - forcing_term[t-1]) * dt

        # Store the computed forcing term
        # Save into Firebase
            db.collection("forcing_terms").document(forcing_term_id).set({
                "forcing_term": float(forcing_term[-1])
            })

            # Return the new forcing term
            return {forcing_term_id: {"forcing_term": float(forcing_term[-1])}}, 201


        # Return the new forcing term
        return {forcing_term_id: {'forcing_term': float(forcing_term[-1])}}, 201

##
## Actually setup the Api resource routing here
##
api.add_resource(ForcingTermList, '/forcing_terms')
api.add_resource(ForcingTerm, '/forcing_terms/<forcing_term_id>')



if __name__ == '__main__':
    app.run(host='0.0.0.0',port=5001)