# A simple scheduling problem using Google OR-Tools CP-SAT solver MODEL 1

from ortools.sat.python import cp_model

def solve_simple_schedule():
    model = cp_model.CpModel()

    faculty = 'Prof. Ada'
    subject = 'Intro to CS'
    classroom = 'Room 101'
    timeslots = ['Mon_9am', 'Mon_10am','Mon_11am']
    required_hours = 2

    class_vars = {}
    for t in timeslots:
        class_vars[(subject,faculty,classroom,t)] = model.NewBoolVar(f'class_{subject}_{t}')

     # The total number of scheduled classes must be exactly equal to required_hours.
    model.Add(sum(class_vars[(subject,faculty,classroom,t)] for t in timeslots) == required_hours)

    solver = cp_model.CpSolver()
    status = solver.Solve(model)

    if status == cp_model.OPTIMAL or status == cp_model.FEASIBLE:
        print(f"Solution found for {subject}:")
        for t in timeslots:
            if solver.BooleanValue(class_vars[(subject,faculty,classroom,t)]):
                print(f"-> Scheduled at {t} in {classroom} with {faculty}")
    else:
        print("No solution found.")

solve_simple_schedule()


                        