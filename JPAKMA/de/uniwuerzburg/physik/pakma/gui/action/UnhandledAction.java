package de.uniwuerzburg.physik.pakma.gui.action;

import java.awt.event.*;
import de.uniwuerzburg.physik.pakma.util.*;


public class UnhandledAction extends ActionStrategy {
    private String desc;

    public UnhandledAction() {
        this.desc = "<unknown>";
    }

    public UnhandledAction( String desc ) {
        this.desc = desc;
    }

    public void actionPerformed( ActionEvent e ) {
        EventLog.out.put( EventLog.WARN, this,
                          "Unhandled action '"
                          + desc + "'" );
    }
}
