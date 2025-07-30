CREATE TABLE IF NOT EXISTS user_daily_log (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id VARCHAR(50) NOT NULL,
    log_date DATE NOT NULL,
    avg_concentration DECIMAL(5,2) DEFAULT 0.0,
    pure_study_time INT NOT NULL DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY uq_user_date (user_id, log_date),
    INDEX idx_log_date (log_date),
    INDEX idx_user_id (user_id)
);
