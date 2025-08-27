import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Settings:
    """
        Project Settings
    """
    project_name = 'EDAanalyzer'
    project_name_short = 'EDA'  # Make sure no space in the short name
    environment = 'production'  # Valid options are 'local', 'staging' and 'production'
    allowed_origins = ['*']
    allowed_credentials = False
    authentication_modes = []  # Valid options are 'basic', 'ad' and 'all'

    def __init__(self) -> None:
        """
                    Initiate Project Settings
                """
        # Set the project environment
        project_environment_env_variable = self.project_name_short + '_PROJECT_ENVIRONMENT'
        project_environment = os.getenv(project_environment_env_variable)

        if project_environment is None:
            raise ValueError(f'{project_environment_env_variable} environment variable is not set.')

        if project_environment.lower() not in ['local', 'staging', 'production']:
            raise ValueError(f'Invalid value set for {project_environment_env_variable}.')

        self.environment = project_environment.lower()

        # Set the allowed credentials
        if self.environment in ['local', 'staging']:
            self.allowed_credentials = True

        # Set the allowed origins
        allowed_origins_env_variable = self.project_name_short + '_ALLOWED_ORIGINS'
        allowed_origins = os.getenv(allowed_origins_env_variable)

        if allowed_origins is None:
            raise ValueError(f'{allowed_origins_env_variable} environment variable is not set.')

        for origin in allowed_origins.split(','):
            self.allowed_origins.append(origin)

        # Set the authentication mode
        authentication_modes_env_variable = self.project_name_short + '_AUTHENTICATION_MODES'
        authentication_modes = os.getenv(authentication_modes_env_variable)

        if authentication_modes is None:
            raise ValueError(f'{authentication_modes_env_variable} environment variable is not set.')

        for mode in authentication_modes.split(','):
            if mode.lower() not in ['basic', 'ad', 'all']:
                raise ValueError(f'Invalid value set for {authentication_modes}.')
            self.authentication_modes.append(mode.lower())

        if 'basic' in self.authentication_modes or 'all' in self.authentication_modes:
            self.authentication_basic_enabled = True

        if 'ad' in self.authentication_modes or 'all' in self.authentication_modes:
            self.authentication_ad_enabled = True


settings = Settings()