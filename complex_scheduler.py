# A complex scheduling problem with multiple constraints using Google OR-Tools CP-SAT solver MODEL 3

from collections import defaultdict
from ortools.sat.python import cp_model

def solve_complex_schedule():
    model = cp_model.CpModel()

    # Data
    faculties = ['Prof. Ada', 'Prof. Charles','Prof. Grace']
    subjects = ['Math','Physics', 'Chem','History']
    batches = ['Batch A', 'Batch B']
    rooms = ['Room 101', 'Room 202', 'Lab A', 'Lab B']
    timeslots = [f'{day}_{hour:02d}' for day in ['Mon', 'Tue', 'Wed'] for hour in range(9, 13)]

    course_structure = {
        'Math': {'lecture': 2,'lab': 0},
        'Physics': {'lecture': 2,'lab': 1},
        'Chem': {'lecture': 1,'lab': 1},
        'History': {'lecture': 2,'lab': 0},
    }

    faculty_qualifications = {
        'Prof. Ada': ['Math', 'Physics'],
        'Prof. Charles': ['History'],
        'Prof. Grace': ['Physics', 'Chem']
    }

    faculty_unavailability = {
        ('Prof. Ada', 'Tue_10')
    }

    lab_rooms = {'Lab A', 'Lab B'}
    lecture_rooms = set(rooms) - lab_rooms
    
    class_vars = {}
    # Indexing for constraints efficiency and suggestions
    vars_by_faculty_timeslot = defaultdict(list)
    vars_by_room_timeslot = defaultdict(list)
    vars_by_batch_timeslot = defaultdict(list)

    for b in batches:
        for s in subjects:
            for c_type in ['lecture', 'lab']:
                if course_structure[s][c_type] > 0:
                    for f in faculties:
                        if s in faculty_qualifications[f]:
                            for r in rooms:
                                for t in timeslots:
                                    var = model.NewBoolVar(f'class_{b}_{s}_{c_type}_{f}_{r}_{t}')
                                    key = (b,s,c_type,f,r,t)
                                    class_vars[key] = var
                                    vars_by_faculty_timeslot[(f, t)].append(var)
                                    vars_by_room_timeslot[(r, t)].append(var)
                                    vars_by_batch_timeslot[(b, t)].append(var)

    # Constraints
    # CONSTRAINT 1: Each subject must be taught for its required hours.
    for b in batches:
        for s in subjects:
            for c_type, hours in course_structure[s].items():
                if hours > 0:
                    model.Add(sum(class_vars[(b,s,c_type,f,r,t)] 
                                  for f in faculties if s in faculty_qualifications.get(f, [])
                                  for r in rooms
                                  for t in timeslots) == hours)
    
    # CONSTRAINT 2: A faculty can teach at most one class at a time.

    for vars_list in vars_by_faculty_timeslot.values():
        model.AddAtMostOne(vars_list)

    # CONSTRAINT 3: A room can host at most one class at a time.    
    for vars_list in vars_by_room_timeslot.values():
        model.AddAtMostOne(vars_list)

    # CONSTRAINT 4: A batch can attend at most one class at a time.
    for vars_list in vars_by_batch_timeslot.values():
        model.AddAtMostOne(vars_list)

    # CONSTRAINT 5: Labs must be scheduled in lab rooms, lectures in lecture rooms.
    for (b,s,c_type,f,r,t), var in class_vars.items():
        if c_type == 'lab':
            if r not in lab_rooms:
                model.Add(var == 0)
        else:
            if r not in lecture_rooms:
                model.Add(var == 0)

    # CONSTRAINT 6: Faculty unavailability
    for (f, t) in faculty_unavailability:
        for var in vars_by_faculty_timeslot.get((f, t), []):
            model.Add(var == 0)

    # OBJECTIVE: Minimize gaps in faculty schedules (a gap is a free slot between two busy slots on the same day)
    gaps = []
    for f in faculties:
        for day in ['Mon','Tue','Wed']:
            day_slots = [t for t in timeslots if t.startswith(day)]
            for i in range(len(day_slots) - 2):
                t1, t2, t3 = day_slots[i], day_slots[i+1], day_slots[i+2]
                
                # Define boolean variables to indicate if faculty is busy/free in these slots
                is_busy_t1 = model.NewBoolVar(f'is_busy_{f}_{t1}')
                model.Add(sum(vars_by_faculty_timeslot.get((f,t1),[])) > 0).OnlyEnforceIf(is_busy_t1)

                # If not busy, then no classes
                model.Add(sum(vars_by_faculty_timeslot.get((f,t1),[])) == 0).OnlyEnforceIf(is_busy_t1.Not())

                # Similarly for t2 and t3
                is_free_t2 = model.NewBoolVar(f'is_free_{f}_{t2}')
                model.Add(sum(vars_by_faculty_timeslot.get((f,t2),[])) == 0).OnlyEnforceIf(is_free_t2)

                # If not free, then at least one class
                model.Add(sum(vars_by_faculty_timeslot.get((f,t2),[])) > 0).OnlyEnforceIf(is_free_t2.Not())

                # Similarly for t3
                is_busy_t3 = model.NewBoolVar(f'is_busy_{f}_{t3}')
                model.Add(sum(vars_by_faculty_timeslot.get((f,t3),[])) > 0).OnlyEnforceIf(is_busy_t3)

                # If not busy, then no classes
                model.Add(sum(vars_by_faculty_timeslot.get((f,t3),[])) == 0).OnlyEnforceIf(is_busy_t3.Not())

                # A gap occurs if busy at t1, free at t2, busy at t3
                gap_var = model.NewBoolVar(f'gap_{f}_{t1}')
                model.AddBoolAnd([is_busy_t1, is_free_t2, is_busy_t3]).OnlyEnforceIf(gap_var)
                gaps.append(gap_var)

    model.Minimize(sum(gaps))

    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 30.0
    status = solver.Solve(model)

    if status == cp_model.OPTIMAL or status == cp_model.FEASIBLE:
        print("Schedule found:")
        print(f"Total gaps minimized to: {solver.ObjectiveValue()}\n")
        for b in batches:
            print(f"--- Schedule for {b} ---")
            sorted_slots = sorted(timeslots)
            for t in sorted_slots:
                for key, var in class_vars.items():
                    (batch, s, c_type, f, r, slot) = key
                    if batch == b and slot == t and solver.BooleanValue(var):
                        print(f"  {t}: {s} ({c_type}) with {f} in {r}")
        print("\n")
    else:
        print("No solution found.")

solve_complex_schedule()

