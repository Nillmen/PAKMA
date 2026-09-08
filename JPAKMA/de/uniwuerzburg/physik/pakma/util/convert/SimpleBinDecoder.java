//
//  SimpleBinDecoder.java
//  jpakma
//
//  Created by Stefan Schoenberger on Thu Oct 23 2003.
//  Copyright (c) 2003 Stefan Schoenberger. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.util.convert;

import java.io.*;


public class SimpleBinDecoder {
    public byte[] decode( String s ) {
        int len = s.length();
        int blen = len/2;
        byte[] data = new byte[blen];
        StringReader sr = new StringReader( s );
        for ( int i=0; i<blen; i++ ) {
            try {
                int b1 = sr.read();
                int b2 = sr.read();
                b1 = ((b1>='0'&&b1<='9')?b1-'0':b1-'A'+0x0A)&0x0F;
                b2 = ((b2>='0'&&b2<='9')?b2-'0':b2-'A'+0x0A)&0x0F;
                data[i] = (byte)((b1<<4)|b2);
            } catch( Exception e ) {
                data[i] = 0;
            }
        }
        return data;
    }
}
