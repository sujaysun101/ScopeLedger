import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.HexFormat;
import java.util.List;

/**
 * Scope 1/2/3 SHA-256 export-gate manifest verifier for Boreal.
 */
public final class ScopeChecksum {
    public record EmissionEntry(String scope, String period, String category, double tCo2e) {}

    public static String sha256Hex(String payload) {
        try {
            MessageDigest md = MessageDigest.getInstance("SHA-256");
            byte[] digest = md.digest(payload.getBytes(StandardCharsets.UTF_8));
            return HexFormat.of().formatHex(digest);
        } catch (NoSuchAlgorithmException e) {
            throw new IllegalStateException("SHA-256 unavailable", e);
        }
    }

    public static String canonicalize(List<EmissionEntry> entries) {
        StringBuilder sb = new StringBuilder();
        for (EmissionEntry e : entries) {
            if (e.tCo2e() < 0) {
                throw new IllegalArgumentException("Negative emission value not allowed: " + e.category());
            }
            sb.append(e.scope()).append('|')
              .append(e.period()).append('|')
              .append(e.category()).append('|')
              .append(String.format("%.4f", e.tCo2e())).append('\n');
        }
        return sb.toString();
    }

    public static boolean verifyManifest(List<EmissionEntry> entries, String expectedSha256) {
        if (expectedSha256 == null || expectedSha256.isBlank()) {
            return false;
        }
        String actual = sha256Hex(canonicalize(entries));
        return MessageDigest.isEqual(
            actual.getBytes(StandardCharsets.US_ASCII),
            expectedSha256.trim().toLowerCase().getBytes(StandardCharsets.US_ASCII)
        );
    }
}
