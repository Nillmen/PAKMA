package de.uniwuerzburg.physik.pakma.pme.script;

import java.util.EventListener;

public interface PASCLCompileEventListener extends EventListener {
    public void compileEvent( PASCLEvent event );
}
