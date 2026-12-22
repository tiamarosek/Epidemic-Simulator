import sqlite3
import os

# Path to the database, worked out from where this file lives,
# so it works on any computer and from any folder
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "VirusSimulatorDB.db")



def load_viruses(db_path=DB_PATH):
    """Load virus data from SQLite and return as a dictionary."""
    conn = sqlite3.connect(db_path) #connect to the DB
    conn.execute("PRAGMA foreign_keys = ON")  # enable Fk
    cursor = conn.cursor() #create a cursor to execute SQL queries

    cursor.execute("SELECT * FROM virus")#retrieve all records from virus table
    viruses = cursor.fetchall() #fetches all rows returned and stores them

    virus_dict = {} #empty dictionary to store virus data
    for v in viruses: #iterate through records
        virus_id, name, infection_rate, mortality_rate, immunity_duration, immunity_rate, infection_timer = v
        virus_dict[name] = { #store rel attributes in dict
            "infection_rate": infection_rate,
            "mortality_rate": mortality_rate,
            "immunity_duration": immunity_duration,
            "immunity_rate": immunity_rate,
            "infection_timer": infection_timer
        }

    conn.close() #close DB
    return virus_dict #return dictionary


def insert_test_input(text_value,db_name=DB_PATH):
    """Insert test input into database."""
    conn = sqlite3.connect(db_name)  # connect to the DB
    #conn.execute("PRAGMA foreign_keys = ON") #enable Fk
    cursor = conn.cursor()  # create a cursor to execute SQL queries

    cursor.execute(
        "INSERT INTO testinput (nameofvirus) VALUES (?)",
        (text_value,) #insert value into data base
    )

    conn.commit()
    conn.close()

def save_simulation(simulation_name_input,customSlidersArr):

    #global customSlidersArr
    conn = sqlite3.connect(DB_PATH)  # connect to the DB
    conn.execute("PRAGMA foreign_keys = ON")  # enable Fk
    cursor = conn.cursor()  # create a cursor to execute SQL queries
    # reorder to match database
    slider_values = [
        int(customSlidersArr[0].get_value()),  # population_size
        int(customSlidersArr[1].get_value()),  # initial_infected
        float(customSlidersArr[2].get_value()),  # infection_rate
        float(customSlidersArr[3].get_value()),  # death_rate
        int(customSlidersArr[4].get_value()),  # budget
      #  int(customSlidersArr[5].get_value()),  # hospital_capacity
        int(customSlidersArr[5].get_value()),  # immunity_period
        int(customSlidersArr[6].get_value()),  # infection_period
      #  int(customSlidersArr[8].get_value()),  #hospital stay
      #  int(customSlidersArr[9].get_value()),  #hospital efficacy
        float(customSlidersArr[7].get_value()), #compliance rate
    ]

    population_size = slider_values[0]
    initial_infected = slider_values[1]

    #VALIDATION
    if initial_infected > population_size:
        print("Error: Initial infected cannot exceed population size.")
        return  # STOP function here

    #continues only if validation passed
    try:
        cursor.execute("""
            INSERT INTO simulation (
                simulation_name,
                population_size,
                initial_infected,
                infection_rate,
                death_rate,
                budget,
                immunity_period,
                infection_period,
                compliance_rate
               
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (simulation_name_input, *slider_values))

        conn.commit() #commit to save changes
        print("Simulation saved successfully.") #feedback

        # Get the auto-incremented simulation_id
        simulation_id = cursor.lastrowid
        print(f"Simulation saved successfully with ID: {simulation_id}")
        return simulation_id  # Return the ID

    except Exception as e:
        print("Error saving simulation:", e) #return error to user

def load_agent_params(sim_name):
    conn = sqlite3.connect(DB_PATH) #connect to DB
    cursor = conn.cursor() #def cursor
    cursor.execute("SELECT * FROM simulation WHERE simulation_name=?", (sim_name,)) #check clicks
    row = cursor.fetchone() #fetch row
    conn.close() #close db connection

    if row is None: #return if simulation doesn't exist
        print("Simulation not found!")
        return None

    #return values as dict
    loaded_params_dict = {

        "infection_probability": row[4],
        "death_rate": row[5],
        "infection_duration": row[8],
        "immunity_period": row[7],
        #"hospital_duration": row[10],
        #"hospital_capacity": row[7],
        #"hospital_efficacy": row[11],
        #"hospitalisation_rate": row[12],

    }

    return loaded_params_dict




def load_simulation_params(sim_name):
    conn = sqlite3.connect(DB_PATH)  # connect to DB
    cursor = conn.cursor()  # def cursor
    cursor.execute("SELECT * FROM simulation WHERE simulation_name=?", (sim_name,))  # check clicks
    row = cursor.fetchone()  # fetch row
    conn.close()  # close db connection

    if row is None:#return if simulation doesn't exist
        print("Simulation not found!")
        return None

    # #return values as dict
    loaded_params_dict = {
        "population_size": row[2],
        "initial_infected": row[3],
        "budget": row[6],
        "compliance_rate": row[9],

    }

    return loaded_params_dict





def save_timestep_data(simulation_id, timestep, infected, deaths, recovered):
    """
    Save data for a single timestep to the result table.
    """
    conn = sqlite3.connect(DB_PATH) #connect to db
    cursor = conn.cursor() #def cursor

    try:
        #write to db
        cursor.execute("""
            INSERT INTO result 
            (simulation_id, timestep, infected, deaths, recovered)
            VALUES (?, ?, ?, ?, ?)
        """, (simulation_id, timestep, infected, deaths, recovered))

        conn.commit()
        # for debugging
        print(f"Timestep {timestep} saved for simulation {simulation_id}")

        #validation
    except sqlite3.IntegrityError:
        # Handle duplicate timestep - update instead
        print(f"Timestep {timestep} already exists, updating...")
        cursor.execute("""
            UPDATE result 
            SET infected=?, deaths=?, recovered=?
            WHERE simulation_id=? AND timestep=?
        """, (infected, deaths, recovered, simulation_id, timestep))
        conn.commit()

    except sqlite3.Error as e:
        print(f"Database error: {e}")
        conn.rollback()
    finally:
        conn.close() #close db connection

#----------get functions---------------------

def save_historic_simulation(virus_name, virus_data, population_size, initial_infected, budget, compliance_rate):
    """Create a simulation record for a historic virus run so its results can be saved and shown on the dashboard"""
    conn = sqlite3.connect(DB_PATH) #connect to db
    cursor = conn.cursor() #def cursor
    cursor.execute("""
        INSERT INTO simulation (simulation_name, population_size, initial_infected, infection_rate,
                                death_rate, budget, immunity_period, infection_period, compliance_rate)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (virus_name, int(population_size), int(initial_infected), virus_data["infection_rate"],
          virus_data["mortality_rate"], int(budget), virus_data["immunity_duration"],
          virus_data["infection_timer"], float(compliance_rate)))
    conn.commit()
    simulation_id = cursor.lastrowid #id of new record
    conn.close() #close connection
    return simulation_id


def get_simulation_id_by_name(simulation_name):
    """Get the most recent simulation_id for a given name"""
    conn = sqlite3.connect(DB_PATH) #connect to db
    cursor = conn.cursor() #def cursor

    cursor.execute("""
        SELECT simulation_id FROM simulation 
        WHERE simulation_name = ?
        ORDER BY simulation_id DESC LIMIT 1
    """, (simulation_name,)) #return sim id by using desc order

    row = cursor.fetchone()
    conn.close() #close db con

    return row[0] if row else None #return first row if empty or none


def get_simulation_results(simulation_id):
    """Retrieve all time series data for a given simulation"""
    conn = sqlite3.connect(DB_PATH) #connect to db
    cursor = conn.cursor() #def cursor


    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    #print(cursor.fetchall())
    #print("DB exists:", os.path.exists(path))
    #print('hi')

    cursor.execute("""
        SELECT timestep, AVG(infected), 
        AVG(deaths), 
        AVG(recovered) 
        FROM result 
        WHERE simulation_id = ?
        GROUP BY timestep
        ORDER BY timestep
    """, (simulation_id,)) #retrieve current values data

    results = cursor.fetchall()
    conn.close()

    return results #return values for each time step


def clear_simulation_results(simulation_id):
    """Clear all results for a simulation (useful when restarting)"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("DELETE FROM result WHERE simulation_id = ?", (simulation_id,))
    conn.commit()
    conn.close()
    print(f"Cleared results for simulation ID: {simulation_id}")


def save_intervention(simulation_id, intervention_type, start, end):
    """save intervention to DB,
    intervention_type: 'm' for masks, 'l' for lockdown, 'v' for vaccines"""

    conn = sqlite3.connect(DB_PATH)  # connect to db
    cursor = conn.cursor()  # def cursor

    try:#insert into DB
        cursor.execute("""
        INSERT INTO intervention
        (simulation_id, type, start, end)
        VALUES (?, ?, ?, ?) """, (simulation_id, intervention_type, start, end))

        conn.commit() #commit to db
        print(f"Intervention saved for simulation {simulation_id}")

    except sqlite3.Error as e:
        print(f"Database error when saving intervention: {e}") #feedback if not worked
        conn.rollback() # undo all changes made if error
    finally:
        conn.close() #close db no matter outcome

def get_intervention_start(simulation_id):
    conn = sqlite3.connect(DB_PATH) #connect to db
    cursor = conn.cursor() #def cursor

    cursor.execute("""
        SELECT type,start, end
        FROM intervention
        WHERE simulation_id = ?
    """, (simulation_id,))

    #store table results
    result = cursor.fetchone()

    conn.close() #close connection

    #if any interventions then return
    if result:
        return result
    return None


def get_lockdown_actions(simulation_id, total_days):
    """return lockdown actions for a given simulation"""
    conn = sqlite3.connect(DB_PATH) #connect to db
    cursor = conn.cursor() #establish cursor

    #only return where intervention type is lockdown
    cursor.execute("""
        SELECT start, end
        FROM intervention
        WHERE simulation_id = ? AND type = 'l'
    """, (simulation_id,))

    #return all interventions
    interventions = cursor.fetchall()
    #close connection
    conn.close()

    # default: no intervention
    actions = [0] * total_days #no empty actions, no lockdown = 0

    # fill lockdown periods
    for start, end in interventions:
        #iterate through length of lockdown and fill as true
        for day in range(start, end + 1):
            if day < total_days:
                actions[day] = 1
    return actions

def save_policy(simulation_id, policy):
    """save policy for a given simulation"""
    conn = sqlite3.connect(DB_PATH)  # connect to db
    cursor = conn.cursor()  # establish cursor

    # Delete any existing policies for this simulation ID
    cursor.execute("DELETE FROM policy WHERE simulation_id = ?", (simulation_id,))

    #iterate through states and actions in pairs
    for state, action in policy.items():
        infection_state, growth_state, days_state = state
        #insert into table
        cursor.execute("""
                INSERT INTO policy (simulation_id, infection_state, growth_state, days_state, action)
                VALUES (?, ?, ?, ?, ?)
                """, (simulation_id, infection_state, growth_state, days_state, action))

    #commit transaction to keep all changes
    conn.commit()
    conn.close() #close connection
    #debugging
    print(f"Policy saved for simulation {simulation_id}.")

def get_policy(sim_id):
    """retrieve all policies where action is 1 (lockdown)"""
    conn = sqlite3.connect(DB_PATH)  # connect to db
    cursor = conn.cursor()  # establish cursor

    cursor.execute("""
           SELECT infection_state, growth_state, days_state
           FROM policy
           WHERE simulation_id = ? AND action = 1
       """, (sim_id,))  # trailing comma makes this a tuple

    results = cursor.fetchall()  # list of tuples:(infection_state, growth_state, days_state)
    conn.close()

    return results
