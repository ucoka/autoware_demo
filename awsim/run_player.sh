#!/bin/bash
# Runs in the container: start the AWSIM player with its log on the terminal
name=$1; shift
exec "/awsim/$name.x86_64" -logFile - "$@"
