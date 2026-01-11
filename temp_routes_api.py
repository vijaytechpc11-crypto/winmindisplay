@main_bp.route('/api/display-data')
@login_required
def api_display_data():
    from models import EmployeePoints, User
    import re
    
    # Same calculation logic as display_dashboard
    approved_records = EmployeePoints.query.filter_by(status='approved').all()
    
    employee_points_map = {}
    total_kw = 0.0
    
    for r in approved_records:
        kw_p = (r.kw or 0) * 100
        visit_p = 0
        if r.site_visit:
            nums = re.findall(r'\d+', r.site_visit)
            v_count = int(nums[0]) if nums else 1
            visit_p = v_count * 2
            
        points = kw_p + visit_p
        
        if r.employee_id not in employee_points_map:
            employee_points_map[r.employee_id] = 0.0
        employee_points_map[r.employee_id] += points
        
        total_kw += (r.kw or 0)
    
    # Sort and get Top 3 for display
    sorted_items = sorted(employee_points_map.items(), key=lambda x: x[1], reverse=True)[:3]
    
    winners_data = []
    team_points = 0
    
    for idx, (emp_id, total_pts) in enumerate(sorted_items):
        user = User.query.get(emp_id)
        if user:
            # Theme logic matching template
            theme = "theme-diamond" if idx == 0 else "theme-gold" if idx == 1 else "theme-silver"
            badge = "1st Place" if idx == 0 else "2nd Place" if idx == 1 else "3rd Place"
            title = "Diamond Achiever" if idx == 0 else "Gold Achiever" if idx == 1 else "Silver Achiever"
            
            winners_data.append({
                'rank': idx + 1,
                'theme': theme,
                'badgeText': badge,
                'title': title,
                'name': user.name.upper(),
                'initial': user.name[0].upper(),
                'points': f"{int(total_pts)} pts" # Formatting as string with pts
            })
            
    # Calculate Total Team Points
    team_points = sum(employee_points_map.values())
    
    return jsonify({
        'winners': winners_data,
        'stats': {
            'total_kw': f"{round(total_kw, 1)} kW",
            'total_points': f"{int(team_points)} pts",
            'total_visits': len(approved_records)
        }
    })
