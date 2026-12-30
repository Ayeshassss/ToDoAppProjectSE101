CREATE TABLE IF NOT EXISTS Users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL
);

CREATE TABLE IF NOT EXISTS ToDoData (
    item VARCHAR(255) NOT NULL,
    started DATETIME,
    due DATETIME,
    done DATETIME,
    status ENUM('not started', 'in progress', 'finished') NOT NULL DEFAULT 'not started',
    user_id INT NOT NULL,
    PRIMARY KEY (user_id, item),
    FOREIGN KEY (user_id) REFERENCES Users(id) ON DELETE CASCADE,
    CONSTRAINT chk_done_date CHECK ((status = 'finished' AND done IS NOT NULL) OR (status !='finished' AND done IS NULL))
);

CREATE TABLE IF NOT EXISTS Tags (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    name VARCHAR(50) NOT NULL,
    UNIQUE (user_id, name),
    UNIQUE (id, user_id),
    FOREIGN KEY (user_id) REFERENCES Users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS TaskTags (
    user_id INT NOT NULL,
    item VARCHAR(255) NOT NULL,
    tag_id INT NOT NULL,
    PRIMARY KEY (user_id, item, tag_id),
    FOREIGN KEY (user_id, item) REFERENCES ToDoData(user_id, item) ON DELETE CASCADE,
    FOREIGN KEY (tag_id, user_id) REFERENCES Tags(id, user_id) ON DELETE CASCADE
);