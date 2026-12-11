"""
 -----------------------------------------------------------------------------
 MIT License

 Copyright (c) 2026 ECOLE POLYTECHNIQUE FEDERALE DE LAUSANNE, Switzerland, BioImaging And Optics Platform (BIOP)

 Permission is hereby granted, free of charge, to any person obtaining a copy
 of this software and associated documentation files (the "Software"), to deal
 in the Software without restriction, including without limitation the rights
 to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
 copies of the Software, and to permit persons to whom the Software is
 furnished to do so, subject to the following conditions:

 The above copyright notice and this permission notice shall be included in all
 copies or substantial portions of the Software.

 THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
 IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
 FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
 AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
 LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
 OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
 SOFTWARE.
 ------------------------------------------------------------------------------
 Created by Rémy Dornier

"""

import omero.scripts as scripts
from omero.gateway import BlitzGateway
from omero.rtypes import rstring
import time

P_TIME = "Time to run (minutes)"
P_PING_TIME = "Time interval for ping (secondes)"
P_DO_PING = "Ping connection"

def sleep(conn, script_params):

    time_to_sleep = script_params[P_TIME]
    ping_time_interval = script_params[P_PING_TIME]
    do_ping = script_params[P_DO_PING]

    if do_ping:
        conn.c.enableKeepAlive(ping_time_interval)

    for t in range(time_to_sleep):
        print("Sleep another minute...", t)
        time.sleep(60)

    message = "End of sleep"
    return message


def run_script():

    client = scripts.client(
        'Just wait script',
        """
    This script simply wait a certain amount of time, doing nothing
        """,
        scripts.Int(
            P_TIME, optional=False, grouping="1",
            description="Time to run without in minute",
            default=11, min=1),
        scripts.Bool(
            P_DO_PING, optional=False, grouping="2",
            description="Allow for recurrent ping connection during script to avoid Ice Connection Lost Exception",
            default=True),
        scripts.Int(
            P_PING_TIME, optional=False, grouping="3",
            description="Time interval between two connection ping in seconds.",
            default=570, min=60),

        authors=["Rémy Dornier"],
        institutions=["EPFL - BIOP"],
        contact="omero@groupes.epfl.ch",
        version="1.0.0"
    )

    try:
        # process the list of args above.
        script_params = {}
        for key in client.getInputKeys():
            if client.getInput(key):
                script_params[key] = client.getInput(key, unwrap=True)

        # wrap client to use the Blitz Gateway
        conn = BlitzGateway(client_obj=client)

        print("script params")
        for k, v in script_params.items():
            print(k, v)
        message = sleep(conn, script_params)
        client.setOutput("Message", rstring(message))

    except AssertionError as err:
        client.setOutput("ERROR", rstring(err))
        raise AssertionError(str(err))
    finally:
        client.closeSession()


if __name__ == "__main__":
    run_script()