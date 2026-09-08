package de.uniwuerzburg.physik.pakma.pme.script;

import java.util.EventListener;

public interface PASCLRuntimeEventListener extends EventListener {
    public void runtimeExecEvent( PASCLEvent event );
    public void runtimeEvent( PASCLEvent event );
    public void runtimePrintEvent( PASCLEvent event );
}
