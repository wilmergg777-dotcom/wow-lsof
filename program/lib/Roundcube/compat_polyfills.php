<?php

/*
 +-----------------------------------------------------------------------+
 | PHP 8.4 / 8.5 compatibility polyfills                                 |
 | This file is part of the Roundcube Webmail client                     |
 |                                                                       |
 | Roundcube 1.7.7 core uses features introduced in PHP 8.4/8.5:         |
 |  - the Pdo\Mysql class (db/mysql.php), provided by symfony's          |
 |    polyfill-php84 only since v1.34, which requires PHP >= 7.2;        |
 |  - the array_first() and array_last() functions, provided by          |
 |    symfony's polyfill-php85, which requires PHP >= 7.2.               |
 |                                                                       |
 | This file provides the same definitions on PHP 7.1 too. Definitions   |
 | copied from symfony/polyfill-php84 and symfony/polyfill-php85         |
 | (MIT license). Loaded via composer "files" autoload.                  |
 +-----------------------------------------------------------------------+
 */

namespace {
    if (!function_exists('array_first')) {
        function array_first(array $array)
        {
            $key = array_key_first($array);

            return $key === null ? null : $array[$key];
        }
    }

    if (!function_exists('array_last')) {
        function array_last(array $array)
        {
            $key = array_key_last($array);

            return $key === null ? null : $array[$key];
        }
    }

    // PHP 8.0 string helpers (definitions from symfony/polyfill-php80, MIT license)
    if (!function_exists('str_contains')) {
        function str_contains(?string $haystack, ?string $needle)
        {
            return '' === $needle || false !== strpos($haystack, $needle);
        }
    }

    if (!function_exists('str_starts_with')) {
        function str_starts_with(?string $haystack, ?string $needle)
        {
            return 0 === strncmp($haystack, $needle, \strlen($needle));
        }
    }

    if (!function_exists('str_ends_with')) {
        function str_ends_with(?string $haystack, ?string $needle)
        {
            if ('' === $needle || $needle === $haystack) {
                return true;
            }

            if ('' === $haystack) {
                return false;
            }

            $needleLength = \strlen($needle);

            return $needleLength <= \strlen($haystack) && 0 === substr_compare($haystack, $needle, -$needleLength);
        }
    }

    if (!function_exists('preg_last_error_msg')) {
        function preg_last_error_msg()
        {
            switch (preg_last_error()) {
                case \PREG_NO_ERROR: return 'No error';
                case \PREG_INTERNAL_ERROR: return 'Internal error';
                case \PREG_BACKTRACK_LIMIT_ERROR: return 'Backtrack limit exhausted';
                case \PREG_RECURSION_LIMIT_ERROR: return 'Recursion limit exhausted';
                case \PREG_BAD_UTF8_ERROR: return 'Malformed UTF-8 data';
                case \PREG_BAD_UTF8_OFFSET_ERROR: return 'Offset doesn\'t correspond to the begin of a valid UTF-8 code point';
                case \PREG_JIT_STACKLIMIT_ERROR: return 'PCRE JIT stack limit exhausted';
            }

            return 'Unknown error';
        }
    }
}

namespace Pdo {
    use PDO;

    if (\PHP_VERSION_ID < 80400 && \extension_loaded('pdo_mysql')) {
        // Feature detection for non-mysqlnd; see also https://www.php.net/manual/en/class.pdo-mysql.php#pdo-mysql.constants.attr-max-buffer-size
        if (\defined('PDO::MYSQL_ATTR_MAX_BUFFER_SIZE') && \defined('PDO::MYSQL_ATTR_READ_DEFAULT_FILE') && \defined('PDO::MYSQL_ATTR_READ_DEFAULT_GROUP')) {
            class Mysql extends \PDO
            {
                public const ATTR_COMPRESS = \PDO::MYSQL_ATTR_COMPRESS;
                public const ATTR_DIRECT_QUERY = \PDO::MYSQL_ATTR_DIRECT_QUERY;
                public const ATTR_FOUND_ROWS = \PDO::MYSQL_ATTR_FOUND_ROWS;
                public const ATTR_IGNORE_SPACE = \PDO::MYSQL_ATTR_IGNORE_SPACE;
                public const ATTR_INIT_COMMAND = \PDO::MYSQL_ATTR_INIT_COMMAND;
                public const ATTR_LOCAL_INFILE = \PDO::MYSQL_ATTR_LOCAL_INFILE;
                public const ATTR_LOCAL_INFILE_DIRECTORY = \PHP_VERSION_ID >= 80100 ? \PDO::MYSQL_ATTR_LOCAL_INFILE_DIRECTORY : 1015;
                public const ATTR_MAX_BUFFER_SIZE = \PDO::MYSQL_ATTR_MAX_BUFFER_SIZE;
                public const ATTR_MULTI_STATEMENTS = \PDO::MYSQL_ATTR_MULTI_STATEMENTS;
                public const ATTR_READ_DEFAULT_FILE = \PDO::MYSQL_ATTR_READ_DEFAULT_FILE;
                public const ATTR_READ_DEFAULT_GROUP = \PDO::MYSQL_ATTR_READ_DEFAULT_GROUP;
                public const ATTR_SERVER_PUBLIC_KEY = \PDO::MYSQL_ATTR_SERVER_PUBLIC_KEY;
                public const ATTR_SSL_CA = \PDO::MYSQL_ATTR_SSL_CA;
                public const ATTR_SSL_CAPATH = \PDO::MYSQL_ATTR_SSL_CAPATH;
                public const ATTR_SSL_CERT = \PDO::MYSQL_ATTR_SSL_CERT;
                public const ATTR_SSL_CIPHER = \PDO::MYSQL_ATTR_SSL_CIPHER;
                public const ATTR_SSL_KEY = \PDO::MYSQL_ATTR_SSL_KEY;
                public const ATTR_USE_BUFFERED_QUERY = \PDO::MYSQL_ATTR_USE_BUFFERED_QUERY;

                public function __construct(string $dsn, ?string $username = null, ?string $password = null, ?array $options = null)
                {
                    parent::__construct($dsn, $username, $password, $options);

                    if ('mysql' !== $driver = $this->getAttribute(\PDO::ATTR_DRIVER_NAME)) {
                        throw new \PDOException(\sprintf('Pdo\Mysql::__construct() cannot be used for connecting to the "%s" driver', $driver));
                    }
                }

                public static function connect(string $dsn, ?string $username = null, ?string $password = null, ?array $options = null): self
                {
                    try {
                        return new self($dsn, $username, $password, $options);
                    } catch (\PDOException $e) {
                        throw preg_match('/^Pdo\\\\Mysql::__construct\(\) cannot be used for connecting to the "([a-z]+)" driver/', $e->getMessage(), $matches) ? new \PDOException(\sprintf('Pdo\Mysql::connect() cannot be used for connecting to the "%s" driver', $matches[1])) : $e;
                    }
                }
            }
        } elseif (\defined('PDO::MYSQL_ATTR_SSL_VERIFY_SERVER_CERT')) {
            class Mysql extends \PDO
            {
                public const ATTR_COMPRESS = \PDO::MYSQL_ATTR_COMPRESS;
                public const ATTR_DIRECT_QUERY = \PDO::MYSQL_ATTR_DIRECT_QUERY;
                public const ATTR_FOUND_ROWS = \PDO::MYSQL_ATTR_FOUND_ROWS;
                public const ATTR_IGNORE_SPACE = \PDO::MYSQL_ATTR_IGNORE_SPACE;
                public const ATTR_INIT_COMMAND = \PDO::MYSQL_ATTR_INIT_COMMAND;
                public const ATTR_LOCAL_INFILE = \PDO::MYSQL_ATTR_LOCAL_INFILE;
                public const ATTR_LOCAL_INFILE_DIRECTORY = \PHP_VERSION_ID >= 80100 ? \PDO::MYSQL_ATTR_LOCAL_INFILE_DIRECTORY : 1015;
                // public const ATTR_MAX_BUFFER_SIZE = PDO::MYSQL_ATTR_MAX_BUFFER_SIZE; // disabled for mysqlnd
                public const ATTR_MULTI_STATEMENTS = \PDO::MYSQL_ATTR_MULTI_STATEMENTS;
                // public const ATTR_READ_DEFAULT_FILE = PDO::MYSQL_ATTR_READ_DEFAULT_FILE; // disabled for mysqlnd
                // public const ATTR_READ_DEFAULT_GROUP = PDO::MYSQL_ATTR_READ_DEFAULT_GROUP; // disabled for mysqlnd
                public const ATTR_SERVER_PUBLIC_KEY = \PDO::MYSQL_ATTR_SERVER_PUBLIC_KEY;
                public const ATTR_SSL_CA = \PDO::MYSQL_ATTR_SSL_CA;
                public const ATTR_SSL_CAPATH = \PDO::MYSQL_ATTR_SSL_CAPATH;
                public const ATTR_SSL_CERT = \PDO::MYSQL_ATTR_SSL_CERT;
                public const ATTR_SSL_CIPHER = \PDO::MYSQL_ATTR_SSL_CIPHER;
                public const ATTR_SSL_KEY = \PDO::MYSQL_ATTR_SSL_KEY;
                public const ATTR_SSL_VERIFY_SERVER_CERT = \PDO::MYSQL_ATTR_SSL_VERIFY_SERVER_CERT;
                public const ATTR_USE_BUFFERED_QUERY = \PDO::MYSQL_ATTR_USE_BUFFERED_QUERY;

                public function __construct(string $dsn, ?string $username = null, ?string $password = null, ?array $options = null)
                {
                    parent::__construct($dsn, $username, $password, $options);

                    if ('mysql' !== $driver = $this->getAttribute(\PDO::ATTR_DRIVER_NAME)) {
                        throw new \PDOException(\sprintf('Pdo\Mysql::__construct() cannot be used for connecting to the "%s" driver', $driver));
                    }
                }

                public static function connect(string $dsn, ?string $username = null, ?string $password = null, ?array $options = null): self
                {
                    try {
                        return new self($dsn, $username, $password, $options);
                    } catch (\PDOException $e) {
                        throw preg_match('/^Pdo\\\\Mysql::__construct\(\) cannot be used for connecting to the "([a-z]+)" driver/', $e->getMessage(), $matches) ? new \PDOException(\sprintf('Pdo\Mysql::connect() cannot be used for connecting to the "%s" driver', $matches[1])) : $e;
                    }
                }
            }
        } else {
            class Mysql extends \PDO
            {
                public const ATTR_COMPRESS = \PDO::MYSQL_ATTR_COMPRESS;
                public const ATTR_DIRECT_QUERY = \PDO::MYSQL_ATTR_DIRECT_QUERY;
                public const ATTR_FOUND_ROWS = \PDO::MYSQL_ATTR_FOUND_ROWS;
                public const ATTR_IGNORE_SPACE = \PDO::MYSQL_ATTR_IGNORE_SPACE;
                public const ATTR_INIT_COMMAND = \PDO::MYSQL_ATTR_INIT_COMMAND;
                public const ATTR_LOCAL_INFILE = \PDO::MYSQL_ATTR_LOCAL_INFILE;
                public const ATTR_LOCAL_INFILE_DIRECTORY = \PHP_VERSION_ID >= 80100 ? \PDO::MYSQL_ATTR_LOCAL_INFILE_DIRECTORY : 1015;
                // public const ATTR_MAX_BUFFER_SIZE = PDO::MYSQL_ATTR_MAX_BUFFER_SIZE; // disabled for mysqlnd
                public const ATTR_MULTI_STATEMENTS = \PDO::MYSQL_ATTR_MULTI_STATEMENTS;
                // public const ATTR_READ_DEFAULT_FILE = PDO::MYSQL_ATTR_READ_DEFAULT_FILE; // disabled for mysqlnd
                // public const ATTR_READ_DEFAULT_GROUP = PDO::MYSQL_ATTR_READ_DEFAULT_GROUP; // disabled for mysqlnd
                public const ATTR_SERVER_PUBLIC_KEY = \PDO::MYSQL_ATTR_SERVER_PUBLIC_KEY;
                public const ATTR_SSL_CA = \PDO::MYSQL_ATTR_SSL_CA;
                public const ATTR_SSL_CAPATH = \PDO::MYSQL_ATTR_SSL_CAPATH;
                public const ATTR_SSL_CERT = \PDO::MYSQL_ATTR_SSL_CERT;
                public const ATTR_SSL_CIPHER = \PDO::MYSQL_ATTR_SSL_CIPHER;
                public const ATTR_SSL_KEY = \PDO::MYSQL_ATTR_SSL_KEY;
                public const ATTR_USE_BUFFERED_QUERY = \PDO::MYSQL_ATTR_USE_BUFFERED_QUERY;

                public function __construct(string $dsn, ?string $username = null, ?string $password = null, ?array $options = null)
                {
                    parent::__construct($dsn, $username, $password, $options);

                    if ('mysql' !== $driver = $this->getAttribute(\PDO::ATTR_DRIVER_NAME)) {
                        throw new \PDOException(\sprintf('Pdo\Mysql::__construct() cannot be used for connecting to the "%s" driver', $driver));
                    }
                }

                public static function connect(string $dsn, ?string $username = null, ?string $password = null, ?array $options = null): self
                {
                    try {
                        return new self($dsn, $username, $password, $options);
                    } catch (\PDOException $e) {
                        throw preg_match('/^Pdo\\\\Mysql::__construct\(\) cannot be used for connecting to the "([a-z]+)" driver/', $e->getMessage(), $matches) ? new \PDOException(\sprintf('Pdo\Mysql::connect() cannot be used for connecting to the "%s" driver', $matches[1])) : $e;
                    }
                }
            }
        }
    }
}
