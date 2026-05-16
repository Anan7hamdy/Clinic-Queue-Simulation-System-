import random
import pandas as pd
import matplotlib.pyplot as plt

#  (Data Configuration)

TYPE_PROBS = {'Middle': 0.7, 'Elderly': 0.2, 'Emergency': 0.1}
INTER_ARRIVAL_DIST = {2: 0.10, 5: 0.30, 7: 0.25, 10: 0.35}

SERVICE_NORMAL_DIST = {5: 0.20, 7: 0.30, 10: 0.50}
SERVICE_EMERG_DIST = {7: 0.20, 10: 0.50, 15: 0.30}

def get_random_value(distribution):
    r = random.random()
    cumulative = 0.0
    for value, prob in distribution.items():
        cumulative += prob
        if r <= cumulative:
            return value
    return list(distribution.keys())[-1]

def get_patient_type():
    r = random.random()
    if r <= 0.7: return 'Middle'
    elif r <= 0.9: return 'Elderly'
    else: return 'Emergency'






# 2(Simulation Engine)
def run_simulation(num_patients=20):
    doc1_free_time = 0
    doc2_free_time = 0
    
    arrival_clock = 0
    simulation_data = []

    print(f"Starting Simulation for {num_patients} Patients...\n")

    for i in range(1, num_patients + 1):
        patient_type = get_patient_type()
        
        if i == 1:
            inter_arrival = 0
        else:
            inter_arrival = get_random_value(INTER_ARRIVAL_DIST)
        
        arrival_clock += inter_arrival
        
        if patient_type == 'Emergency':
            service_duration = get_random_value(SERVICE_EMERG_DIST)
        else:
            service_duration = get_random_value(SERVICE_NORMAL_DIST)
        # doctors choise
        assigned_doc = 0
        start_time = 0
        
        if patient_type == 'Emergency':
            if doc1_free_time <= doc2_free_time:
                assigned_doc = 1
                start_time = max(arrival_clock, doc1_free_time)
            else:
                if doc1_free_time <= doc2_free_time:
                    assigned_doc = 1
                    start_time = max(arrival_clock, doc1_free_time)
                else:
                    assigned_doc = 2
                    start_time = max(arrival_clock, doc2_free_time)
            
        elif patient_type == 'Elderly':
            assigned_doc = 2
            start_time = max(arrival_clock, doc2_free_time)
            
        elif patient_type == 'Middle':
            if doc1_free_time <= arrival_clock:
                assigned_doc = 1
                start_time = arrival_clock
            else:
                if doc1_free_time <= doc2_free_time:
                    assigned_doc = 1
                    start_time = max(arrival_clock, doc1_free_time)
                else:
                    assigned_doc = 2
                    start_time = max(arrival_clock, doc2_free_time)

        #Renge and waiting condition
        waiting_time = start_time - arrival_clock
        reneg = False
        
        if patient_type == 'Middle' and waiting_time > 30:
            if random.random() <= 0.3:
                reneg = True
                waiting_time = 30
                service_duration = 0
                start_time = 0
        
        end_time = 0
        
# special for doctor
        doc1_start = '-'
        doc1_service = '-'
        doc1_end = '-'
        
        doc2_start = '-'
        doc2_service = '-'
        doc2_end = '-'

        if not reneg:
            end_time = start_time + service_duration
            
            if assigned_doc == 1:
                doc1_start = start_time
                doc1_service = service_duration
                doc1_end = end_time
                doc1_free_time = end_time
            else:
                doc2_start = start_time
                doc2_service = service_duration
                doc2_end = end_time
                doc2_free_time = end_time

        # data registeration
        simulation_data.append({
            '#': i,
            'Type': patient_type,
            'Inter Arr': inter_arrival if i > 1 else 0,
            'Arr Clock': arrival_clock,
            'Svc Time': service_duration,
            'Doc': assigned_doc if not reneg else 'Left',
          
            'D1 Start': doc1_start,
            'D1 Svc': doc1_service,
            'D1 End': doc1_end,

            'D2 Start': doc2_start,
            'D2 Svc': doc2_service,
            'D2 End': doc2_end,
            
            'Wait': waiting_time,
            'Reneg': 'Yes' if reneg else 'No'
        })

    return pd.DataFrame(simulation_data)







# Main 

df_result = run_simulation(num_patients=20)

print("\n SIMULATION TABLE \n")
try:
    print(df_result.to_markdown(index=False))
except ImportError:
    print(df_result.to_string(index=False))




print("\n\n PERFORMANCE STATISTICS \n")

# 1. Average Examination Time

avg_svc = df_result[df_result['Doc'] != 'Left'].groupby('Type')['Svc Time'].mean()
print("[1] Average Examination Time per Patient Type:")
print(avg_svc.to_string())

# 2. Average Waiting Time

avg_wait_type = df_result.groupby('Type')['Wait'].mean()
total_avg_wait = df_result['Wait'].mean()
print("\n[2] Average Waiting Time:")
print("    Per Type:\n" + avg_wait_type.to_string())
print(f"    Overall: {total_avg_wait:.2f} minutes")

# 3. Maximum Waiting Time

max_wait = df_result['Wait'].max()
print(f"\n[3] Maximum Waiting Time: {max_wait} minutes")

# 4. Probability of Waiting

wait_count = df_result[df_result['Wait'] > 0].shape[0]
total_patients = len(df_result)
prob_wait = wait_count / total_patients
print(f"\n[4] Probability of Waiting: {prob_wait:.2%} ({wait_count}/{total_patients})")

# 5. Idle Time

finish_time_d1 = pd.to_numeric(df_result['D1 End'], errors='coerce').max()
finish_time_d2 = pd.to_numeric(df_result['D2 End'], errors='coerce').max()
finish_time = max(finish_time_d1, finish_time_d2)

work_doc1 = pd.to_numeric(df_result['D1 Svc'], errors='coerce').sum()
work_doc2 = pd.to_numeric(df_result['D2 Svc'], errors='coerce').sum()

idle_doc1 = finish_time - work_doc1
idle_doc2 = finish_time - work_doc2

print(f"\n[5] Doctors Idle Time:")
print(f"    Simulation ended at: {finish_time} minutes")
print(f"    Doctor 1: Idle {idle_doc1} mins ({(idle_doc1/finish_time)*100:.1f}%)")
print(f"    Doctor 2: Idle {idle_doc2} mins ({(idle_doc2/finish_time)*100:.1f}%)")

print("\n[6] Effect of adding 3rd Doctor:")
print("    Average waiting time will decrease")
print("    Idle time for doctors will increase")
print("    Better service for emergency cases")





# graph
def plot_waiting_distribution(df):
    waits = df['Wait']
    
    plt.figure(figsize=(10, 6))
    bins = range(0, int(waits.max()) + 5, 1) 
    counts, edges, bars = plt.hist(waits, bins=bins, color='skyblue', edgecolor='black', rwidth=0.8)
    
    plt.title('Patient Waiting Time Distribution', fontsize=14)
    plt.xlabel('Waiting Time (Minutes)', fontsize=12)
    plt.ylabel('Number of Patients', fontsize=12)
    plt.xticks(bins)
    plt.grid(axis='y', linestyle='--', alpha=0.7)
    
    for bar in bars:
        yval = bar.get_height()
        if yval > 0:
            plt.text(bar.get_x() + bar.get_width()/2, yval + 0.5, int(yval), ha='center', va='bottom')

    plt.show()

plot_waiting_distribution(df_result)


