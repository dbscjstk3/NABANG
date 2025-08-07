CREATE TABLE IF NOT EXISTS challenge (
   challenge_id BIGINT AUTO_INCREMENT PRIMARY KEY,
   title VARCHAR(255) NOT NULL,
    requirements INT NOT NULL,
    started_at DATETIME NOT NULL,
    finished_at DATETIME NOT NULL,
    score INT NOT NULL
);
