RULES = [
    # 1 painting/sketching/drawing -> Visual Arts
    (('field', '?x', 'visual_arts'), [('interest', '?x', 'painting')]),
    # 2 kathak/bharatanatyam/odissi -> Performing Arts - Dance
    (('field', '?x', 'performing_arts_dance'), [('interest', '?x', 'kathak')]),
    # 3 bollywood/contemporary/hip-hop -> choreography etc
    (('can_explore', '?x', 'choreography_dance_instruction'), [('interest', '?x', 'contemporary_dance')]),
    # 4 singing/classical music/instruments -> Performing Arts - Music
    (('field', '?x', 'performing_arts_music'), [('interest', '?x', 'singing')]),
    # 5 hindustani/carnatic -> professional training, BPA Music
    (('can_explore', '?x', 'bpa_music_training'), [('interest', '?x', 'hindustani_music')]),
    # 6 music field + Class 12 -> BPA Music route
    (('route', '?x', 'bpa_music'), [('field', '?x', 'performing_arts_music'), ('education', '?x', 'class12')]),
    # 7 guitar/tabla/piano/violin -> instrumentalist, teacher
    (('role', '?x', 'instrumentalist_or_music_teacher'), [('interest', '?x', 'tabla')]),
    # 8 acting/drama/theatre -> Performing Arts - Theatre
    (('field', '?x', 'performing_arts_theatre'), [('interest', '?x', 'acting')]),
    # 9 filmmaking/cinematography -> film production
    (('can_explore', '?x', 'film_production'), [('interest', '?x', 'filmmaking')]),
    # 10 photography -> Visual Communication and Photography
    (('field', '?x', 'visual_communication_photography'), [('interest', '?x', 'photography')]),
    # 11 writing -> creative writing, screenwriting...
    (('can_explore', '?x', 'creative_writing_publishing'), [('interest', '?x', 'writing')]),
    # 12 fashion designing/costume -> fashion & costume design
    (('can_explore', '?x', 'fashion_costume_design'), [('interest', '?x', 'fashion_design')]),
    # 13 pottery/sculpture/handicrafts -> Applied Arts and Craft Design
    (('field', '?x', 'applied_arts_craft'), [('interest', '?x', 'pottery')]),
    # 14 visual arts field + Class 12 -> BFA route
    (('route', '?x', 'bfa'), [('field', '?x', 'visual_arts'), ('education', '?x', 'class12')]),
    # 15 completed BPA -> performer, choreographer, instructor...
    (('role', '?x', 'performer_choreographer_instructor'), [('completed', '?x', 'bpa')]),
]

# test people (add more with different interests/education)
TEST_FACTS = [
    ('interest', 'ananya', 'singing'), ('education', 'ananya', 'class12'),
    ('interest', 'rohan', 'painting'), ('education', 'rohan', 'class12'),
    ('interest', 'meera', 'kathak'),   ('education', 'meera', 'class10'),
    ('interest', 'kabir', 'tabla'),    ('completed', 'kabir', 'bpa'),
]