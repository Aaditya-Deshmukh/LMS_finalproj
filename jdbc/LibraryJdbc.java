import java.io.*;
import java.nio.charset.StandardCharsets;
import java.sql.*;
import java.util.Base64;
import java.util.Properties;

/**
 * Runs database requests from Flask. One Java process keeps one JDBC
 * connection open, so all statements in a transaction use the same connection.
 */
public class LibraryJdbc {
    public static void main(String[] args) throws IOException {
        BufferedReader input = new BufferedReader(new InputStreamReader(System.in, StandardCharsets.UTF_8));
        PrintWriter output = new PrintWriter(System.out, true, StandardCharsets.UTF_8);
        try (Connection connection = open()) {
            output.println("OK");
            String line;
            while ((line = input.readLine()) != null) {
                String[] parts = line.split("\\t", -1);
                try {
                    switch (parts[0]) {
                        case "SELECT" -> select(connection, parts, output);
                        case "WRITE" -> write(connection, parts, output);
                        case "BEGIN" -> {
                            connection.setTransactionIsolation(Connection.TRANSACTION_READ_COMMITTED);
                            connection.setAutoCommit(false);
                            output.println("OK");
                        }
                        case "COMMIT" -> {
                            connection.commit();
                            connection.setAutoCommit(true);
                            output.println("OK");
                        }
                        case "ROLLBACK" -> {
                            connection.rollback();
                            connection.setAutoCommit(true);
                            output.println("OK");
                        }
                        case "CLOSE" -> { return; }
                        default -> throw new SQLException("Unknown JDBC command.");
                    }
                } catch (SQLException error) {
                    sendError(output, error);
                }
            }
        } catch (SQLException error) {
            sendError(output, error);
        }
    }

    private static Connection open() throws SQLException {
        String host = System.getenv("LIBRARY_JDBC_HOST");
        String port = System.getenv("LIBRARY_JDBC_PORT");
        String database = System.getenv("LIBRARY_JDBC_DATABASE");
        Properties properties = new Properties();
        properties.setProperty("user", System.getenv("LIBRARY_JDBC_USER"));
        properties.setProperty("password", System.getenv("LIBRARY_JDBC_PASSWORD"));
        properties.setProperty("connectTimeout", "5000");
        properties.setProperty("socketTimeout", "15000");
        properties.setProperty("useServerPrepStmts", "true");
        return DriverManager.getConnection("jdbc:mysql://" + host + ":" + port + "/" + database, properties);
    }

    private static void select(Connection connection, String[] parts, PrintWriter output) throws SQLException {
        try (PreparedStatement statement = connection.prepareStatement(decode(parts[1]))) {
            bind(statement, parts);
            try (ResultSet result = statement.executeQuery()) {
                ResultSetMetaData metadata = result.getMetaData();
                int columns = metadata.getColumnCount();
                // Collect the result before replying so a SQL error cannot leave a partial reply.
                StringBuilder response = new StringBuilder("ROWS");
                for (int i = 1; i <= columns; i++) {
                    response.append('\t').append(encode(metadata.getColumnLabel(i)));
                }
                response.append('\n');
                while (result.next()) {
                    for (int i = 1; i <= columns; i++) {
                        if (i > 1) response.append('\t');
                        response.append(pack(result.getObject(i)));
                    }
                    response.append('\n');
                }
                output.println(response.append("END"));
            }
        }
    }

    private static void write(Connection connection, String[] parts, PrintWriter output) throws SQLException {
        try (PreparedStatement statement = connection.prepareStatement(
                decode(parts[1]), Statement.RETURN_GENERATED_KEYS)) {
            bind(statement, parts);
            statement.executeUpdate();
            try (ResultSet keys = statement.getGeneratedKeys()) {
                output.println("KEY\t" + (keys.next() ? keys.getLong(1) : 0));
            }
        }
    }

    // Bind each value separately from the SQL text.
    private static void bind(PreparedStatement statement, String[] parts) throws SQLException {
        for (int i = 2; i < parts.length; i++) {
            String value = parts[i];
            if (value.equals("N")) {
                statement.setObject(i - 1, null);
            } else if (value.startsWith("I")) {
                statement.setLong(i - 1, Long.parseLong(value.substring(1)));
            } else if (value.startsWith("D")) {
                statement.setDate(i - 1, Date.valueOf(value.substring(1)));
            } else {
                statement.setString(i - 1, decode(value.substring(1)));
            }
        }
    }

    private static String pack(Object value) {
        if (value == null) return "N";
        if (value instanceof Boolean) return Boolean.TRUE.equals(value) ? "I1" : "I0";
        if (value instanceof java.math.BigDecimal) return "M" + value;
        if (value instanceof Number) return "I" + value;
        if (value instanceof Date) return "D" + value;
        return "S" + encode(value.toString());
    }

    private static void sendError(PrintWriter output, SQLException error) {
        // Only the error code and SQL state are returned to Flask.
        String state = error.getSQLState() == null ? "" : error.getSQLState();
        output.println("ERROR\t" + error.getErrorCode() + "\t" + state);
    }

    private static String encode(String value) {
        return Base64.getEncoder().encodeToString(value.getBytes(StandardCharsets.UTF_8));
    }

    private static String decode(String value) {
        return new String(Base64.getDecoder().decode(value), StandardCharsets.UTF_8);
    }
}
