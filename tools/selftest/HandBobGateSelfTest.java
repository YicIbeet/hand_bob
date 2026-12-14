/**
 * Offline truth-table test for {@code HandBobGate}. Compiled and run by
 * {@code tools/test_offline.py}; needs only the gate source, no Minecraft jars.
 *
 * <p>Note: the 1.21.1 project shipped this file with a Python docstring at the
 * top, which is not valid Java; the javac step there silently fell back to SKIP.
 * This port fixes the header so the truth table actually runs.</p>
 */
import org.ibeet.handbob.HandBobGate;

public final class HandBobGateSelfTest {

    private static int checks;
    private static int failures;

    private HandBobGateSelfTest() {
    }

    public static void main(String[] args) {
        // 8 combinations of enabled x viewBobbing x applyWhenViewBobbingOff.
        for (int i = 0; i < 8; i++) {
            boolean enabled = (i & 1) != 0;
            boolean viewBobbing = (i & 2) != 0;
            boolean applyOff = (i & 4) != 0;
            expect(enabled && (viewBobbing || applyOff), enabled, viewBobbing, applyOff, 1.0D);
        }
        // strength edges: 0 and negative mean "no motion"; positive keeps the gate.
        expect(false, true, true, true, 0.0D);
        expect(false, true, true, true, -1.0D);
        expect(true, true, true, false, 0.5D);
        expect(true, true, false, true, 0.5D);
        expect(false, true, false, false, 0.5D);

        System.out.println((checks - failures) + "/" + checks);
        if (failures > 0) {
            System.exit(1);
        }
    }

    private static void expect(boolean expected, boolean enabled, boolean viewBobbing,
                               boolean applyOff, double strength) {
        checks++;
        boolean actual = HandBobGate.shouldApply(enabled, viewBobbing, applyOff, strength);
        if (actual != expected) {
            failures++;
            System.out.println("FAIL enabled=" + enabled
                    + " viewBobbing=" + viewBobbing
                    + " applyOff=" + applyOff
                    + " strength=" + strength
                    + " expected=" + expected
                    + " actual=" + actual);
        }
    }
}
