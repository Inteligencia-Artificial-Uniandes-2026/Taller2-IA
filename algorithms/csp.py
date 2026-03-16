from __future__ import annotations

from collections import deque
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from algorithms.problems_csp import DroneAssignmentCSP


def backtracking_search(csp: DroneAssignmentCSP) -> dict[str, str] | None:
    """
    Basic backtracking search without optimizations.

    Tips:
    - An assignment is a dictionary mapping variables to values (e.g. {X1: Cell(1,2), X2: Cell(3,4)}).
    - Use csp.assign(var, value, assignment) to assign a value to a variable.
    - Use csp.unassign(var, assignment) to unassign a variable.
    - Use csp.is_consistent(var, value, assignment) to check if an assignment is consistent with the constraints.
    - Use csp.is_complete(assignment) to check if the assignment is complete (all variables assigned).
    - Use csp.get_unassigned_variables(assignment) to get a list of unassigned variables.
    - Use csp.domains[var] to get the list of possible values for a variable.
    - Use csp.get_neighbors(var) to get the list of variables that share a constraint with var.
    - Add logs to measure how good your implementation is (e.g. number of assignments, backtracks).

    You can find inspiration in the textbook's pseudocode:
    Artificial Intelligence: A Modern Approach (4th Edition) by Russell and Norvig, Chapter 5: Constraint Satisfaction Problems
    """
    # TODO: Implement your code here
    return backtrack(csp, {})
    

def backtrack(csp: DroneAssignmentCSP, assignment: dict[str, str]) -> dict[str, str] | None:
  if csp.is_complete(assignment):
    return assignment
  var = csp.get_unassigned_variables(assignment)[0]
  for value in csp.domains[var]:
    if csp.is_consistent(var, value, assignment):
      csp.assign(var, value, assignment)
      result = backtrack(csp, assignment)
      if result is not None:
        return result
      csp.unassign(var, assignment)
  return None
      
def backtracking_fc(csp: DroneAssignmentCSP) -> dict[str, str] | None:
    """
    Backtracking search with Forward Checking.

    Tips:
    - Forward checking: After assigning a value to a variable, eliminate inconsistent values from
      the domains of unassigned neighbors. If any neighbor's domain becomes empty, backtrack immediately.
    - Save domains before forward checking so you can restore them on backtrack.
    - Use csp.get_neighbors(var) to get variables that share constraints with var.
    - Use csp.is_consistent(neighbor, val, assignment) to check if a value is still consistent.
    - Forward checking reduces the search space by detecting failures earlier than basic backtracking.
    """
    # TODO: Implement your code here
    domain_save = csp.domains.copy()
    result = backtrack_fc(csp, {})
    csp.domains = domain_save
    return result
  
def backtrack_fc(csp: DroneAssignmentCSP, assignment: dict[str, str]) -> dict[str, str] | None:
  if csp.is_complete(assignment):
    return assignment
  var = csp.get_unassigned_variables(assignment)[0]
  for value in csp.domains[var]:
    if csp.is_consistent(var, value, assignment):
      csp.assign(var, value, assignment)
      
      neighbors = csp.get_neighbors(var)
      domain_backup = {}
      for neighbor in neighbors:
        domain_backup[neighbor] = csp.domains[neighbor].copy()
        if neighbor not in assignment:
          nuevo_dominio = []
          for val in csp.domains[neighbor]:
            if csp.is_consistent(neighbor, val, assignment):
              nuevo_dominio.append(val)
          csp.domains[neighbor] = nuevo_dominio
          if not csp.domains[neighbor]: 
            break
      else:  
        result = backtrack_fc(csp, assignment)
        if result is not None:
          return result
      
      for neighbor in neighbors:
        csp.domains[neighbor] = domain_backup[neighbor]
      csp.unassign(var, assignment)
  return None
    
    


def backtracking_ac3(csp: DroneAssignmentCSP) -> dict[str, str] | None:
    """
    Backtracking search with AC-3 arc consistency.

    Tips:
    - AC-3 enforces arc consistency: for every pair of constrained variables (Xi, Xj), every value
      in Xi's domain must have at least one supporting value in Xj's domain.
    - Run AC-3 before starting backtracking to reduce domains globally.
    - After each assignment, run AC-3 on arcs involving the assigned variable's neighbors.
    - If AC-3 empties any domain, the current assignment is inconsistent - backtrack.
    - You can create helper functions such as:
      - a values_compatible function to check if two variable-value pairs are consistent with the constraints.
      - a revise function that removes unsupported values from one variable's domain.
      - an ac3 function that manages the queue of arcs to check and calls revise.
      - a backtrack function that integrates AC-3 into the search process.
    """
    dominios = {}
    
    for var in csp.domains:
      dominios[var] = csp.domains[var].copy()
    
    if not ac3(csp):
      csp.domains = dominios
      return None

    result = backtrack_ac3(csp, {})
    
    csp.domains = dominios
    return result
  
def backtrack_ac3(csp: DroneAssignmentCSP, assignment: dict[str, str]) -> dict[str, str] | None:
  if csp.is_complete(assignment):
    return assignment
  var = csp.get_unassigned_variables(assignment)[0]
  for value in csp.domains[var]:
    if csp.is_consistent(var, value, assignment):
      csp.assign(var, value, assignment)
      if ac3(csp):
        result = backtrack_ac3(csp, assignment)
        if result is not None:
          return result
      csp.unassign(var, assignment)
  return None

def ac3(csp: DroneAssignmentCSP) -> bool:
  queue = deque()
  
  for xi in csp.domains:
    for xj in csp.get_neighbors(xi):
      queue.append((xi,xj))
  
  while queue: 
    xi, xj = queue.popleft()
    
    if revise(csp, xi, xj):
      if len(csp.domains[xi]) == 0:
        return False
      for xk in csp.get_neighbors(xi):
        if xk != xj:
          queue.append((xk, xi))
  
  return True
    
def revise(csp: DroneAssignmentCSP, xi: str, xj: str) -> bool:
    revisado = False
    nuevo_dominio = []

    for x in csp.domains[xi]:
        soportado = False

        for y in csp.domains[xj]:
            if csp.is_consistent(xi, x, {xj: y}) and csp.is_consistent(xj, y, {xi: x}):
                soportado = True
                break

        if soportado:
            nuevo_dominio.append(x)
        else:
            revisado = True

    csp.domains[xi] = nuevo_dominio
    return revisado

def backtracking_mrv_lcv(csp: DroneAssignmentCSP) -> dict[str, str] | None:
    """
    Backtracking with Forward Checking + MRV + LCV.

    Tips:
    - Combine the techniques from backtracking_fc, mrv_heuristic, and lcv_heuristic.
    - MRV (Minimum Remaining Values): Select the unassigned variable with the fewest legal values.
      Tie-break by degree: prefer the variable with the most unassigned neighbors.
    - LCV (Least Constraining Value): When ordering values for a variable, prefer
      values that rule out the fewest choices for neighboring variables.
    - Use csp.get_num_conflicts(var, value, assignment) to count how many values would be ruled out for neighbors if var=value is assigned.
    """
    # TODO: Implement your code here (BONUS)
    return None