from repositories import ProjectRepo, TrackRepo, ClipRepo, UserRepo, Projects, Tracks, Clips, Users


def get_project_repo() -> ProjectRepo:
    return Projects()


def get_track_repo() -> TrackRepo:
    return Tracks()


def get_clip_repo() -> ClipRepo:
    return Clips()


def get_user_repo() -> UserRepo:
    return Users()
