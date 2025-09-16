# A more complex scheduling problem using Google OR-Tools CP-SAT solver MODEL 2

from collections import defaultdict
from ortools.sat.python import cp_model

def solve_intermediate_schedule():
    model = cp_model.CpModel()
    faculties = ['Prof. Ada', 'Prof. Charles']
    subjects = ['Science', 'Math', 'History']
    batches = ['Batch A']
    rooms = ['Room 101', 'Room 202']
    timeslots = ['Mon_9am', 'Mon_10am', 'Tue_9am', 'Tue_10am']

    subject_hours = {'Math': 2, 'Science': 1, 'History': 1}
    faculty_qualifications = {
        'Prof. Ada': ['Math', 'Science'],
        'Prof. Charles': ['History']
    }

    class_vars = {}
    for b in batches:
        for s in subjects:
            for f in faculties:
                if s in faculty_qualifications[f]:
                    for r in rooms:
                        for t in timeslots:
                            class_vars[(b,s,f,r,t)] = model.NewBoolVar(f'class_{b}_{s}_{f}_{r}_{t}')

    # Constraints
    # CONSTRAINT 1: Each subject must be taught for its required hours.
    for b in batches:
        for s in subjects:
            model.Add(sum(class_vars[(b,s,f,r,t)] 
                          for f in faculties if s in faculty_qualifications.get(f, [])
                          for r in rooms 
                          for t in timeslots) == subject_hours[s])

    # CONSTRAINT 2: A faculty can teach at most one class at a time.        
    for f in faculties:
        for t in timeslots:
            model.AddAtMostOne(class_vars[(b,s,f,r,t)]
                                for b in batches 
                                for s in subjects if s in faculty_qualifications.get(f, [])
                                for r in rooms)
            
    # CONSTRAINT 3: A room can host at most one class at a time.
    for r in rooms:
        for t in timeslots:
            model.AddAtMostOne(class_vars[(b,s,f,r,t)]
                                for b in batches 
                                for s in subjects 
                                for f in faculties if s in faculty_qualifications.get(f, []))

    # CONSTRAINT 2: A faculty can teach at most one class at a time.
    for b in batches:
        for t in timeslots:
            model.AddAtMostOne(class_vars[(b,s,f,r,t)]
                                for s in subjects 
                                for f in faculties if s in faculty_qualifications.get(f, [])
                                for r in rooms)
            
    solver = cp_model.CpSolver()
    status = solver.Solve(model)

    if status == cp_model.OPTIMAL or status == cp_model.FEASIBLE:
        print("Schedule found:")
        for b in batches:
            print(f"\nSchedule for {b}:")
            for t in timeslots:
                for s in subjects:
                    for f in faculties:
                        if s in faculty_qualifications.get(f, []):
                            for r in rooms:
                                if solver.BooleanValue(class_vars[(b,s,f,r,t)]):
                                    print(f"-> {s} at {t} in {r} with {f}")
            print("\n")
    else:
        print("No solution found.")

solve_intermediate_schedule()