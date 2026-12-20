
class RecoveryManager:

    def __init__(self, max_retries=2):

        self.max_retries = max_retries

        self.retry_counts = {}

        print("RecoveryManager initialized.")
        print("Maximum retries:", max_retries)

    def should_retry(self, object_id, failed_state):

        key = (object_id, failed_state)

        attempts = self.retry_counts.get(key, 0)

        if attempts < self.max_retries:

            self.retry_counts[key] = attempts + 1

            print(
                "[RECOVERY] Retry",
                self.retry_counts[key],
                "for",
                object_id,
                "at state",
                failed_state
            )

            return True

        print(
            "[RECOVERY] Maximum retries reached for",
            object_id,
            "at state",
            failed_state
        )

        return False

    def reset_retries(self, object_id, failed_state):

        key = (object_id, failed_state)

        self.retry_counts[key] = 0

        print(
            "[RECOVERY] Retry counter reset for",
            object_id,
            "at state",
            failed_state
        )
