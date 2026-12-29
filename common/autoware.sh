# shellcheck shell=bash
# Shared by all demos: source this file, then call
#   aw_run <command...>              start the container and run a command in it
#   aw_python <file.py> [args...]    run a script of this repository in that container
#
# Set before calling:
#   AW_NAME          container name (required)
#   AW_IMAGE         official image tag, or a full image name with ":" (default: below)
#   AW_DOCKER_ARGS   array of extra "docker run" options (optional)
#   AW_RENDER        "nvidia" (default) or "software", if RViz crashes on the GPU
#
# Paths inside the container: /autoware_map and /autoware_demo
# (this repository), both read-only, and /autoware.rviz

AW_COMMON=$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")
AW_IMAGE=${AW_IMAGE:-universe-jazzy-2.1.1}

aw_run() {
    local opts=(--rm -i --name "${AW_NAME:?}" --hostname "$(hostname)" --shm-size=2g --cap-add=NET_ADMIN
        -e QT_X11_NO_MITSHM=1
        -e DISPLAY="$DISPLAY" -e XAUTHORITY=/tmp/.xauth
        -e HOST_UID="$(id -u)" -e HOST_GID="$(id -g)"
        -v "$XAUTHORITY":/tmp/.xauth:ro -v /tmp/.X11-unix:/tmp/.X11-unix:ro
        -v "$AW_COMMON/cyclonedds.xml":/home/aw/cyclonedds.xml:ro
        -v "$AW_COMMON/autoware.rviz":/autoware.rviz:ro
        -v "$AW_COMMON/..":/autoware_demo:ro
        -v "$HOME/autoware_map":/autoware_map:ro)
    if [ "${AW_RENDER:-nvidia}" = software ]; then
        opts+=(-e LIBGL_ALWAYS_SOFTWARE=1 -e __GLX_VENDOR_LIBRARY_NAME=mesa)
    else
        # Without /dev/dri the 3D view stays black. Bind-mount it instead of using --device,
        # to keep the host's access rights for the non-root user in the container.
        opts+=(--gpus all -e NVIDIA_DRIVER_CAPABILITIES=all
            -v /dev/dri:/dev/dri --device-cgroup-rule "c 226:* rw")
    fi
    [ -t 0 ] && [ -t 1 ] && opts+=(-t)
    local image=$AW_IMAGE
    [[ $image == *:* ]] || image=ghcr.io/autowarefoundation/autoware:$image
    docker run "${opts[@]}" "${AW_DOCKER_ARGS[@]}" "$image" "$@"
}

aw_python() {
    local tty=()
    [ -t 0 ] && [ -t 1 ] && tty=(-t)
    # shellcheck disable=SC2016 # expanded inside the container
    docker exec -i "${tty[@]}" -e PYTHONDONTWRITEBYTECODE=1 "${AW_NAME:?}" \
        bash -c 'source /opt/autoware/setup.bash; exec python3 "/autoware_demo/$0" "$@"' "$@"
}
