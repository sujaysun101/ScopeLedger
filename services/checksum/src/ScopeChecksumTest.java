import java.util.List;

public final class ScopeChecksumTest {
    private static void assertTrue(boolean ok, String msg) {
        if (!ok) throw new AssertionError("FAIL: " + msg);
    }

    public static void main(String[] args) {
        var entries = List.of(
            new ScopeChecksum.EmissionEntry("scope_1", "2026-Q4", "fleet_diesel", 12.5),
            new ScopeChecksum.EmissionEntry("scope_2", "2026-Q4", "grid_electricity", 44.25),
            new ScopeChecksum.EmissionEntry("scope_3", "2026-Q4", "business_travel", 8.1)
        );
        String digest = ScopeChecksum.sha256Hex(ScopeChecksum.canonicalize(entries));
        assertTrue(digest.length() == 64, "Expected 64-char SHA-256 hex");
        assertTrue(ScopeChecksum.verifyManifest(entries, digest), "Expected valid manifest to verify");
        assertTrue(!ScopeChecksum.verifyManifest(entries, "0".repeat(64)), "Expected mismatched digest to fail");
        System.out.println("ScopeChecksumTest: ALL PASSED");
    }
}
