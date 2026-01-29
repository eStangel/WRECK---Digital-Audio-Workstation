from repositories import ProjectRepo, TrackRepo, Projects, Tracks


def get_project_repo() -> ProjectRepo:
    return Projects()


def get_track_repo() -> TrackRepo:
    return Tracks()